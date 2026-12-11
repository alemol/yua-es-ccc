# Changelog

## 1.1.0 — 2026-12-11

The text of the corpus is unchanged: `YUA_ES_communicative_contexts_corpus_v1.tsv` and `contexts.tsv` are byte-identical to version 1.0.0 (SHA-256 `2dd8b667cf80ff98e589503720319b34ce02e7d6e3d190450054a33ab1d168c5` and `82820cfb242decdcf78e1c37e1f1a639159325cc9c6727c5293a361f68a5dce6`), so all `Phrase_ID`s and published results remain valid.

Added:
- `splits/`: train/dev/test splits that keep each variant group in a single split, with a report.
- `scripts/`: consolidation (`build_corpus.py`), validation (`validate.py`), variant analysis (`analyze_variants.py`), splits (`make_splits.py`) and baseline breakdown by distance to the training data (`analyze_baseline_by_distance.py`).
- `data/raw/`: the 35 raw topic files from which the corpus is consolidated.
- `analysis/`: variant groups, variant report and the list of removed duplicates.
- `audit/`: design and results of the human quality audit.
- `baseline_results/`: configuration, training log, metrics and test outputs of the NLLB-200 baseline.
- `KNOWN_ISSUES.md`: pairs flagged with a major error in the audit, with the corrections proposed.
- `CHANGELOG.md`.

Changed:
- `README.md`, `DATASHEET.md` and `CITATION.cff` updated: creation process, contributors, orthography, quality, splits, AmericasNLP 2025 and a caution about evaluating on the AmericasNLP data.

## 1.0.0 — 2026-06-15

First public release: 14,332 pairs in 31 communicative contexts.
