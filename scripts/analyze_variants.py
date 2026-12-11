#!/usr/bin/env python3
"""Analyse phrase variants and duplicates in YUA-ES-CCC and assign variant groups.

Tokenization (for analysis only): lowercase, punctuation removed, whitespace split.
Apostrophes are kept because they are part of Yucatec Maya orthography.

Variant groups. Two pairs belong to the same group when
  (a) their Maya sides are identical (ignoring case and punctuation), or
  (b) their Spanish sides are identical (ignoring case and punctuation), or
  (c) their Maya sides differ by at most one word (one substitution, insertion
      or deletion) AND their Spanish sides also differ by at most one word.
Groups are the connected components of this relation. Rule (c) captures the
template variation of the source material (change of person, aspect, polarity
or one lexical slot); rules (a) and (b) keep every repeated sentence in a single
group, so that no sentence can appear on both sides of a train/test boundary.

Outputs (in --out):
  variant_groups.tsv   Phrase_ID, group_id
  variant_report.json  all statistics
  variant_report.md    human-readable summary, including a per-context table

Usage
  python3 analyze_variants.py --release data/v1.0.0 --out analysis
"""
import argparse
import collections
import csv
import json
import os
import re
import statistics

PUNCT = re.compile(r"[¿?¡!.,;:\"“”«»()\[\]…]")
# Gendered Spanish forms that collapse to a single Maya form (Yucatec Maya does
# not mark gender on pronouns or verbs). Used only to estimate how many repeated
# Maya sentences are explained by this.
GENDER = {"ella": "él", "el": "él", "ellas": "ellos", "nosotras": "nosotros",
          "vosotras": "vosotros", "la": "el", "las": "los", "una": "un",
          "esta": "este", "estas": "estos", "esa": "ese", "esas": "esos",
          "aquella": "aquel", "aquellas": "aquellos"}


def tok(s):
    return tuple(PUNCT.sub(" ", s.lower()).split())


def neighbours(t):
    keys = [t]
    if len(t) >= 3:  # avoid linking two-word phrases through a single shared word
        keys += [t[:i] + t[i + 1:] for i in range(len(t))]
    return keys


def within_one(a, b):
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def gender_key(t):
    out = []
    for w in t:
        w = GENDER.get(w, w)
        if len(w) > 3 and w.endswith("as"):
            w = w[:-2] + "os"
        elif len(w) > 3 and w.endswith("a"):
            w = w[:-1] + "o"
        out.append(w)
    return tuple(out)


class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[max(a, b)] = min(a, b)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--release", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(os.path.join(args.release, "YUA_ES_communicative_contexts_corpus_v1.tsv"), encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))[1:]
    with open(os.path.join(args.release, "contexts.tsv"), encoding="utf-8") as fh:
        labels = {r[0]: r[1] for r in list(csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))[1:]}
    n = len(rows)
    TY = [tok(r[1]) for r in rows]
    TE = [tok(r[2]) for r in rows]

    # --- duplicates on each side ---------------------------------------------
    by_y = collections.defaultdict(list)
    by_e = collections.defaultdict(list)
    for i, r in enumerate(rows):
        by_y[r[1]].append(i)
        by_e[r[2]].append(i)
    rep_y = {k: v for k, v in by_y.items() if len(v) > 1}
    rep_e = {k: v for k, v in by_e.items() if len(v) > 1}
    gender_explained = sum(1 for v in rep_y.values() if len({gender_key(TE[i]) for i in v}) == 1)

    # --- one-word neighbours on the Maya side ---------------------------------
    idx = collections.defaultdict(set)
    for i, t in enumerate(TY):
        for k in neighbours(t):
            idx[k].add(i)
    has_neighbour = 0
    dsu = DSU(n)
    for i, t in enumerate(TY):
        cand = set()
        for k in neighbours(t):
            cand |= idx[k]
        cand.discard(i)
        if any(TY[j] != t and within_one(t, TY[j]) for j in cand):
            has_neighbour += 1
        for j in cand:
            if j > i and within_one(t, TY[j]) and within_one(TE[i], TE[j]):
                dsu.union(i, j)
    # rules (a) and (b), on normalized tokens so that case and punctuation do not matter
    for T in (TY, TE):
        same = collections.defaultdict(list)
        for i, t in enumerate(T):
            same[t].append(i)
        for v in same.values():
            for j in v[1:]:
                dsu.union(v[0], j)

    # deterministic group ids, ordered by first member
    roots, gid = {}, []
    for i in range(n):
        r = dsu.find(i)
        if r not in roots:
            roots[r] = f"VG{len(roots) + 1:05d}"
        gid.append(roots[r])
    size = collections.Counter(gid)
    sizes = sorted(size.values(), reverse=True)
    ctx_per_group = collections.defaultdict(set)
    for i, r in enumerate(rows):
        ctx_per_group[gid[i]].add(r[3])

    # --- per-context table ---------------------------------------------------
    per_ctx = []
    for cid, label in labels.items():
        ii = [i for i, r in enumerate(rows) if r[3] == cid]
        per_ctx.append({
            "context_id": cid, "label": label, "pairs": len(ii),
            "unique_yua": len({rows[i][1] for i in ii}),
            "unique_es": len({rows[i][2] for i in ii}),
            "variant_groups": len({gid[i] for i in ii}),
            "mean_len_yua": round(statistics.mean(len(rows[i][1].split()) for i in ii), 2),
            "mean_len_es": round(statistics.mean(len(rows[i][2].split()) for i in ii), 2),
        })

    wy = [len(r[1].split()) for r in rows]
    we = [len(r[2].split()) for r in rows]
    report = {
        "pairs": n,
        "words_yua_whitespace": sum(wy), "words_es_whitespace": sum(we),
        "types_yua_whitespace": len({w for r in rows for w in r[1].split()}),
        "types_es_whitespace": len({w for r in rows for w in r[2].split()}),
        "types_yua_normalized": len({w for t in TY for w in t}),
        "types_es_normalized": len({w for t in TE for w in t}),
        "mean_len_yua": round(statistics.mean(wy), 2), "mean_len_es": round(statistics.mean(we), 2),
        "median_len_yua": statistics.median(wy), "median_len_es": statistics.median(we),
        "max_len_yua": max(wy), "max_len_es": max(we),
        "unique_yua": len(by_y), "unique_es": len(by_e),
        "repeated_yua_sentences": len(rep_y), "pairs_with_repeated_yua": sum(len(v) for v in rep_y.values()),
        "repeated_yua_explained_by_gender": gender_explained,
        "repeated_es_sentences": len(rep_e), "pairs_with_repeated_es": sum(len(v) for v in rep_e.values()),
        "max_yua_renderings_of_one_es": max(len(v) for v in by_e.values()),
        "pairs_with_one_word_yua_neighbour": has_neighbour,
        "variant_groups": len(size),
        "singleton_groups": sum(1 for s in sizes if s == 1),
        "pairs_in_multi_member_groups": sum(s for s in sizes if s > 1),
        "largest_groups": sizes[:10],
        "mean_group_size": round(statistics.mean(sizes), 2),
        "groups_spanning_contexts": sum(1 for v in ctx_per_group.values() if len(v) > 1),
        "per_context": per_ctx,
    }

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "variant_groups.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("Phrase_ID\tgroup_id\n")
        for r, g in zip(rows, gid):
            fh.write(f"{r[0]}\t{g}\n")
    with open(os.path.join(args.out, "variant_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)

    pct = lambda x: f"{100 * x / n:.1f}%"
    md = [
        "# YUA-ES-CCC v1.0.0: variants and duplicates", "",
        f"- Pairs: {n:,}",
        f"- Words (whitespace tokens): YUA {report['words_yua_whitespace']:,}; ES {report['words_es_whitespace']:,}",
        f"- Word types (whitespace tokens, case-sensitive): YUA {report['types_yua_whitespace']:,}; ES {report['types_es_whitespace']:,}",
        f"- Word types (lowercased, punctuation removed): YUA {report['types_yua_normalized']:,}; ES {report['types_es_normalized']:,}",
        f"- Phrase length in words: mean YUA {report['mean_len_yua']} / ES {report['mean_len_es']}; "
        f"median {report['median_len_yua']} / {report['median_len_es']}; max {report['max_len_yua']} / {report['max_len_es']}",
        f"- Unique Maya sentences: {report['unique_yua']:,}; unique Spanish sentences: {report['unique_es']:,}",
        f"- Maya sentences with more than one Spanish translation: {len(rep_y):,} "
        f"({report['pairs_with_repeated_yua']:,} pairs); of these, {gender_explained:,} differ only in Spanish gender "
        f"(approximate heuristic)",
        f"- Spanish sentences with more than one Maya rendering: {len(rep_e):,} "
        f"({report['pairs_with_repeated_es']:,} pairs; up to {report['max_yua_renderings_of_one_es']} renderings of one sentence)",
        f"- Pairs whose Maya side has another Maya sentence at one-word distance: {has_neighbour:,} ({pct(has_neighbour)})",
        f"- Variant groups: {len(size):,} ({report['singleton_groups']:,} singletons; "
        f"{report['pairs_in_multi_member_groups']:,} pairs, {pct(report['pairs_in_multi_member_groups'])}, in groups of two or more); "
        f"mean size {report['mean_group_size']}; largest {', '.join(map(str, sizes[:5]))}",
        f"- Groups spanning more than one context: {report['groups_spanning_contexts']}", "",
        "## Per context", "",
        "| ID | Context | Pairs | Unique YUA | Unique ES | Variant groups | Mean len YUA | Mean len ES |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in per_ctx:
        md.append(f"| {c['context_id']} | {c['label']} | {c['pairs']:,} | {c['unique_yua']:,} | {c['unique_es']:,} | "
                  f"{c['variant_groups']:,} | {c['mean_len_yua']} | {c['mean_len_es']} |")
    with open(os.path.join(args.out, "variant_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md[:14]))


if __name__ == "__main__":
    main()
