#!/usr/bin/env python3
"""Validate a YUA-ES-CCC release folder.

Checks
  - files are valid UTF-8 with LF line endings (no carriage returns)
  - corpus has the expected four-column header and no empty YUA/ES fields
  - text fields are NFC-normalized and free of leading/trailing or repeated whitespace
  - Phrase_ID values are unique and strictly sequential (YUAES0000001, ...)
  - no exact duplicate (YUA, ES) pairs
  - every Communicative_Context value resolves to a row of contexts.tsv
  - per-context counts and their sum agree between corpus and contexts.tsv
  - optionally (--splits): every Phrase_ID is assigned to exactly one split,
    splits are train/dev/test only, and no variant group crosses splits

Usage
  python3 validate.py --release data/v1.0.0 [--splits splits/splits.tsv]
Exit status is 0 when all checks pass, 1 otherwise.
"""
import argparse
import os
import re
import sys
import unicodedata

CORPUS = "YUA_ES_communicative_contexts_corpus_v1.tsv"
CONTEXTS = "contexts.tsv"
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail and not ok else ""))


def read_tsv(path):
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8")
        utf8 = True
    except UnicodeDecodeError:
        text, utf8 = raw.decode("utf-8", errors="replace"), False
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return utf8, b"\r" in raw, [ln.split("\t") for ln in lines]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--release", required=True)
    ap.add_argument("--splits")
    args = ap.parse_args()

    utf8, cr, rows = read_tsv(os.path.join(args.release, CORPUS))
    check("corpus is valid UTF-8", utf8)
    check("corpus has no carriage returns", not cr)
    header, body = rows[0], rows[1:]
    check("corpus header", header == ["Phrase_ID", "YUA", "ES", "Communicative_Context"], str(header))
    check("corpus rows have 4 columns", all(len(r) == 4 for r in body))
    body = [r for r in body if len(r) == 4]
    check("no empty YUA/ES fields", all(r[1] and r[2] for r in body))
    clean = all(unicodedata.normalize("NFC", f) == f and re.sub(r"\s+", " ", f).strip() == f
                for r in body for f in (r[1], r[2]))
    check("YUA/ES are NFC with normalized whitespace", clean)
    ids = [r[0] for r in body]
    check("Phrase_ID unique", len(ids) == len(set(ids)))
    expected = [f"YUAES{i:07d}" for i in range(1, len(ids) + 1)]
    check("Phrase_ID strictly sequential", ids == expected)
    pairs = [(r[1], r[2]) for r in body]
    check("no exact duplicate (YUA, ES) pairs", len(pairs) == len(set(pairs)))

    utf8c, crc, crow = read_tsv(os.path.join(args.release, CONTEXTS))
    check("contexts.tsv is valid UTF-8 without carriage returns", utf8c and not crc)
    check("contexts.tsv header", crow[0] == ["Context_ID", "Communicative_Context", "n_phrases"], str(crow[0]))
    ctx = {r[0]: int(r[2]) for r in crow[1:]}
    check("Context_ID unique", len(ctx) == len(crow) - 1)
    used = {}
    for r in body:
        used[r[3]] = used.get(r[3], 0) + 1
    unknown = set(used) - set(ctx)
    check("every Communicative_Context resolves", not unknown, str(sorted(unknown)))
    mism = {k: (used.get(k, 0), v) for k, v in ctx.items() if used.get(k, 0) != v}
    check("per-context counts match contexts.tsv", not mism, str(mism))
    check("sum of n_phrases equals corpus size", sum(ctx.values()) == len(body),
          f"{sum(ctx.values())} vs {len(body)}")

    if args.splits:
        utf8s, crs, srows = read_tsv(args.splits)
        check("splits file is valid UTF-8 without carriage returns", utf8s and not crs)
        check("splits header", srows[0] == ["Phrase_ID", "split", "group_id"], str(srows[0]))
        s = {r[0]: (r[1], r[2]) for r in srows[1:]}
        check("splits cover every Phrase_ID exactly once",
              len(s) == len(srows) - 1 and set(s) == set(ids))
        check("split labels are train/dev/test", {v[0] for v in s.values()} <= {"train", "dev", "test"})
        g = {}
        for split, gid in s.values():
            g.setdefault(gid, set()).add(split)
        crossing = [k for k, v in g.items() if len(v) > 1]
        check("no variant group crosses splits", not crossing, f"{len(crossing)} groups")

    n_fail = results.count(False)
    print(f"\n{len(results) - n_fail}/{len(results)} checks passed")
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
