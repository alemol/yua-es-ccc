#!/usr/bin/env python3
"""Create train/dev/test splits of YUA-ES-CCC grouped by variant group.

Every variant group (see analyze_variants.py) is assigned as a whole to one
split, so that no sentence and none of its close variants appear on both
sides of a split boundary. Assignment is stratified by communicative context:
each group is attributed to its majority context, the groups of each context
are shuffled with a fixed seed, and each group is placed in the split whose
share of that context's pairs is furthest below its target (80/10/10 by
default).

The script also reports residual template overlap: the share of dev/test pairs
whose Maya side has a sentence at one-word distance in train. Such pairs are
not variants by the grouping rule (their Spanish sides differ by more than one
word) but share a template with training material.

Outputs:
  splits.tsv        Phrase_ID, split, group_id
  split_report.md   sizes overall and per context, and template overlap

Usage
  python3 make_splits.py --release data/v1.0.0 --groups analysis/variant_groups.tsv --out splits
"""
import argparse
import collections
import csv
import os
import random
import re

SEED = 20261203
TARGETS = {"train": 0.8, "dev": 0.1, "test": 0.1}
PUNCT = re.compile(r"[¿?¡!.,;:\"“”«»()\[\]…]")


def tok(s):
    return tuple(PUNCT.sub(" ", s.lower()).split())


def neighbours(t):
    keys = [t]
    if len(t) >= 3:
        keys += [t[:i] + t[i + 1:] for i in range(len(t))]
    return keys


def within_one(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--release", required=True)
    ap.add_argument("--groups", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()

    with open(os.path.join(args.release, "YUA_ES_communicative_contexts_corpus_v1.tsv"), encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))[1:]
    with open(os.path.join(args.release, "contexts.tsv"), encoding="utf-8") as fh:
        labels = {r[0]: r[1] for r in list(csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))[1:]}
    with open(args.groups, encoding="utf-8") as fh:
        group_of = {r[0]: r[1] for r in list(csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))[1:]}

    members = collections.defaultdict(list)
    for r in rows:
        members[group_of[r[0]]].append(r)
    group_ctx = {}
    for g, rs in members.items():
        c = collections.Counter(r[3] for r in rs)
        group_ctx[g] = min(c, key=lambda k: (-c[k], k))
    by_ctx = collections.defaultdict(list)
    for g in sorted(members):
        by_ctx[group_ctx[g]].append(g)

    rng = random.Random(args.seed)
    split_of_group = {}
    for ctx in sorted(by_ctx):
        groups = by_ctx[ctx]
        rng.shuffle(groups)
        total = sum(len(members[g]) for g in groups)
        have = dict.fromkeys(TARGETS, 0)
        for g in groups:
            s = max(TARGETS, key=lambda k: (TARGETS[k] * total - have[k], -list(TARGETS).index(k)))
            split_of_group[g] = s
            have[s] += len(members[g])

    split = {r[0]: split_of_group[group_of[r[0]]] for r in rows}
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "splits.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("Phrase_ID\tsplit\tgroup_id\n")
        for r in rows:
            fh.write(f"{r[0]}\t{split[r[0]]}\t{group_of[r[0]]}\n")

    # residual template overlap with train
    idx = collections.defaultdict(list)
    for r in rows:
        if split[r[0]] == "train":
            t = tok(r[1])
            for k in neighbours(t):
                idx[k].append(t)
    overlap = collections.Counter()
    size = collections.Counter(split.values())
    for r in rows:
        s = split[r[0]]
        if s == "train":
            continue
        t = tok(r[1])
        if any(within_one(t, u) for k in neighbours(t) for u in idx.get(k, [])):
            overlap[s] += 1

    n = len(rows)
    md = ["# YUA-ES-CCC splits", "",
          f"Seed {args.seed}; targets train/dev/test = 80/10/10 of pairs per context; "
          "whole variant groups assigned to one split.", "",
          "| Split | Pairs | % | Variant groups | Maya side has a one-word neighbour in train |",
          "|---|---|---|---|---|"]
    for s in TARGETS:
        ng = sum(1 for g, v in split_of_group.items() if v == s)
        ov = "" if s == "train" else f"{overlap[s]:,} ({100 * overlap[s] / size[s]:.1f}%)"
        md.append(f"| {s} | {size[s]:,} | {100 * size[s] / n:.1f}% | {ng:,} | {ov} |")
    md += ["", "## Per context", "", "| ID | Context | Train | Dev | Test |", "|---|---|---|---|---|"]
    per = collections.defaultdict(collections.Counter)
    for r in rows:
        per[r[3]][split[r[0]]] += 1
    for cid, label in labels.items():
        c = per[cid]
        md.append(f"| {cid} | {label} | {c['train']:,} | {c['dev']:,} | {c['test']:,} |")
    with open(os.path.join(args.out, "split_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md[:9]))


if __name__ == "__main__":
    main()
