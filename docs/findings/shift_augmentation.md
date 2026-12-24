# Shift augmentation (E7), 2026-12-24

**Verdict: not shipped.** Queue condition: add ±4 cm⁻¹ shift copies "if the dev selective metrics (E6 table) don't get worse". They get worse.

Dev data only (1481 spectra, 3 labs); sealed tests never loaded. Script: `experiments/shift_aug.py`; full tables in
`experiments/RESULTS_shift.md`. Same protocol as `experiments/run.py`: leave-one-lab-out (LOLO), hidden "other material"
groups plus dev PMMA/AFL as unknowns, every "not sure" score compared at 85% coverage.

## What was tried
Each training spectrum gets copies moved by a random uniform shift in [−s, +s] cm⁻¹ (linear interpolation on the 4 cm⁻¹
grid), then the usual 1st-derivative features. No baseline, ATR-depth or noise effects (unlike E5). The reference library
used for `match` stays un-augmented.

## Results

Forced answer (LOLO balanced accuracy):

| augmentation | seed | LOLO balanced | Frond | Kedzierski | Villegas |
|---|---|---|---|---|---|
| none | – | 0.901 | 0.793 | 0.967 | 0.942 |
| 1 copy, ±4 | 1 | 0.922 | 0.852 | 0.972 | 0.942 |
| 1 copy, ±4 | 2 | 0.924 | 0.852 | 0.977 | 0.942 |
| 2 copies, ±4 | 1 | 0.922 | 0.852 | 0.972 | 0.942 |
| 1 copy, ±2 | 1 | 0.912 | 0.823 | 0.972 | 0.942 |

Selective, 85% coverage, the E6 winner (margin + 70% band veto) and the current production-style score:

| augmentation | seed | margin + veto: wrong / unknowns named | model score + veto: wrong / unknowns named |
|---|---|---|---|
| none | – | **5 / 9.6%** | 12 / 8.8% |
| 1 copy, ±4 | 1 | 6 / 13.2% | 16 / 11.4% |
| 1 copy, ±4 | 2 | 14 / 13.2% | 20 / 12.3% |
| 2 copies, ±4 | 1 | 15 / 14.9% | 19 / 12.3% |
| 1 copy, ±2 | 1 | 7 / 12.3% | 11 / 11.4% |

## Reading
- **Shift is the whole of E5's forced-accuracy gain.** E5 "1 copy, all effects" gave 0.926 and Frond 0.864; shift alone
  gives 0.922–0.924 and Frond 0.852, and E5 "no shift" was slightly *worse* than none (0.893). Frond (FLOPP, a different
  instrument) gains most, consistent with a small wavenumber offset between labs.
- **But it blurs the confidence scores.** Unknowns named rise in every score/veto combination (e.g. 9.6% → 13.2%), and
  wrong answers at fixed coverage rise for margin and model score. A shifted copy teaches the model that a band
  4 cm⁻¹ away is "the same material", which also makes unfamiliar materials look familiar.
- **Seed noise is large.** Two seeds of the same setting give 6 vs 14 wrong answers for margin + veto. At 85% coverage
  only ~1100 answers are scored, so a few spectra near the cutoff swing the count. Any future "ship" decision should
  average ≥5 seeds.
- ±2 cm⁻¹ sits in between on both axes (0.912 forced; 7 wrong / 12.3%).

## Small discrepancy to note
Baseline "margin, no veto" gives 20.2% unknowns named here vs 21.1% in `experiments/RESULTS.md` (E4/E6): one spectrum out
of 114. All other baseline rows match E6 exactly. Not investigated; likely a tie at the coverage cutoff.

## Follow-ups (added to the queue)
- Two-model idea: use a shift-augmented model for the *label* but the un-augmented model's margin for "not sure".
  Dev only, ≥5 seeds.
- Shift robustness probe: score the existing LOLO models on held-out dev spectra moved by ±4 cm⁻¹, to measure how
  sensitive the shipped model is to calibration offsets.
