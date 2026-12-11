#!/usr/bin/env python3
"""Break down the baseline test scores by distance to the training data.

For every test pair, the distance is the smallest word-level edit distance
between its Maya phrase and any Maya phrase in the training split (tokens
lowercased, punctuation removed, as in analyze_variants.py). Test pairs are
bucketed as 1 word, 2 words, or 3 words or more, and chrF++ (sacreBLEU,
word_order=2) is computed for each translation direction and bucket.

Usage (from the repository root):
    python3 scripts/analyze_baseline_by_distance.py \
        --corpus YUA_ES_communicative_contexts_corpus_v1.tsv \
        --splits splits/splits.tsv \
        --predictions baseline_results/test_predictions.tsv \
        --out baseline_results/scores_by_distance.tsv

Requires sacrebleu (tested with 2.4.3).
"""
import argparse
import csv
import re
from collections import defaultdict

from sacrebleu.metrics import CHRF

PUNCT = re.compile(r"[¿?¡!.,;:\"“”«»()\[\]…]")
CAP = 3  # distances of 3 or more share one bucket


def tok(s):
    return tuple(PUNCT.sub(" ", s.lower()).split())


def capped_distance(a, b, cap=CAP):
    """Word-level Levenshtein distance between a and b, capped at `cap`."""
    if abs(len(a) - len(b)) >= cap:
        return cap
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        if min(cur) >= cap:
            return cap
        prev = cur
    return min(prev[-1], cap)


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--splits", required=True)
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    yua = {r["Phrase_ID"]: r["YUA"] for r in read_tsv(args.corpus)}
    split = {r["Phrase_ID"]: r["split"] for r in read_tsv(args.splits)}
    train = sorted({tok(yua[p]) for p, s in split.items() if s == "train"})
    by_len = defaultdict(list)
    for t in train:
        by_len[len(t)].append(t)

    dist = {}
    for pid in (p for p, s in split.items() if s == "test"):
        t = tok(yua[pid])
        best = CAP
        for n in range(len(t) - CAP + 1, len(t) + CAP):
            for u in by_len.get(n, ()):
                best = min(best, capped_distance(t, u))
                if best == 0:
                    break
        dist[pid] = best

    label = {0: "0", 1: "1", 2: "2", CAP: f">={CAP}"}
    groups = defaultdict(lambda: ([], []))
    for r in read_tsv(args.predictions):
        hyps, refs = groups[(r["direction"], label[dist[r["Phrase_ID"]]])]
        hyps.append(r["hypothesis"])
        refs.append(r["reference"])

    chrf = CHRF(word_order=2)
    rows = []
    for (direction, bucket), (hyps, refs) in sorted(groups.items()):
        score = chrf.corpus_score(hyps, [refs]).score
        rows.append({"direction": direction, "distance_words": bucket,
                     "n": len(hyps), "chrf++": f"{score:.2f}"})
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print("\t".join(str(v) for v in r.values()))


if __name__ == "__main__":
    main()
