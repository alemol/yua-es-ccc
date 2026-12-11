# Machine-translation baseline results

`facebook/nllb-200-distilled-600M` fine-tuned on the training split of `splits/splits.tsv` in both directions at once (Yucatec Maya → Spanish and Spanish → Yucatec Maya). NLLB-200 has no language code for Yucatec Maya; the Maya side uses the proxy code `quy_Latn`.

**Training settings:**
- **Optimizer:** Adafactor, learning rate 5e-5, 1,000 warm-up steps, linear decay.
- **Batch and length:** batch size 16, maximum length 64 tokens.
- **Schedule:** up to 10 epochs, with early stopping (patience 2) on the mean dev chrF++.
- **Decoding:** beam size 4 on test.
- **Seed and hardware:** seed 20261203, one Tesla T4 GPU (about 19 minutes per epoch).

The best epoch was the 10th.

## Test results (n = 1,370 per direction)

| Direction | chrF++ | BLEU |
|---|---|---|
| YUA → ES | 83.24 | 72.39 |
| ES → YUA | 82.82 | 70.43 |

chrF++ (sacreBLEU 2.4.3, `word_order=2`) by the smallest word-level edit distance between the test phrase's Maya side and any Maya phrase in the training split:

| Distance | n | YUA → ES | ES → YUA |
|---|---|---|---|
| 1 word | 747 | 85.23 | 87.14 |
| 2 words | 488 | 84.88 | 82.60 |
| 3 words or more | 135 | 68.16 | 66.35 |

## Files

| File | Content |
|---|---|
| `config.json` | All settings and library versions |
| `epochs.tsv` | Training loss and dev chrF++ per epoch |
| `train.log` | Training log |
| `metrics.json` | Test chrF++ and BLEU, overall and for test pairs whose Maya side has / has no one-word neighbour in train |
| `test_predictions.tsv` | Source, reference and hypothesis for every test pair and direction |
| `scores_by_distance.tsv` | The table above, produced by `scripts/analyze_baseline_by_distance.py` |
