# YUA-ES-CCC scripts

All scripts use only the Python 3 standard library, except `analyze_baseline_by_distance.py`, which needs `sacrebleu` (tested with 2.4.3). Run them from the repository root.

| Script | Purpose |
|---|---|
| `build_corpus.py` | Consolidates the 35 raw topic files in `data/raw/` into the corpus and the context table. Reproduces the released files byte for byte. |
| `validate.py` | Checks encoding, schema, normalization, identifiers, duplicates, context counts and, optionally, the splits. |
| `analyze_variants.py` | Measures duplicates and near variants and assigns every pair to a variant group. |
| `make_splits.py` | Builds train/dev/test splits (80/10/10) that keep each variant group in a single split, stratified by context. |
| `analyze_baseline_by_distance.py` | Breaks down the baseline's test chrF++ by word-level edit distance to the training data. |

## Reproduce the release

```bash
# 1. Rebuild the corpus from the raw files and compare with the released files
python3 scripts/build_corpus.py --raw data/raw --out /tmp/yua-es-ccc-build \
    --removed /tmp/yua-es-ccc-build/removed_duplicates.tsv
cmp /tmp/yua-es-ccc-build/YUA_ES_communicative_contexts_corpus_v1.tsv YUA_ES_communicative_contexts_corpus_v1.tsv
cmp /tmp/yua-es-ccc-build/contexts.tsv contexts.tsv

# 2. Variant groups and splits
python3 scripts/analyze_variants.py --release . --out /tmp/yua-es-ccc-analysis
python3 scripts/make_splits.py --release . --groups analysis/variant_groups.tsv --out /tmp/yua-es-ccc-splits
cmp /tmp/yua-es-ccc-splits/splits.tsv splits/splits.tsv

# 3. Validation (20 checks)
python3 scripts/validate.py --release . --splits splits/splits.tsv

# 4. Baseline scores by distance to the training data
python3 scripts/analyze_baseline_by_distance.py \
    --corpus YUA_ES_communicative_contexts_corpus_v1.tsv --splits splits/splits.tsv \
    --predictions baseline_results/test_predictions.tsv --out /tmp/scores_by_distance.tsv
```

## Normalization and deduplication

Every Maya and Spanish string is normalized to Unicode NFC, internal whitespace is collapsed to one space, and both ends are stripped. Spelling is not changed on either side. Exact duplicate (Maya, Spanish) pairs are removed across the whole corpus, keeping the first occurrence; this removed 72 of 14,404 raw rows.

## Variant groups

Two pairs share a variant group when their Maya sides are identical, when their Spanish sides are identical (both ignoring case and punctuation), or when both their Maya sides and their Spanish sides differ by at most one word. Groups are the connected components of this relation. Splits assign whole groups, so no sentence and none of its close variants appear in more than one split.
