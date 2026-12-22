# SpectraIQ training experiments

Dev data only (1481 spectra, 3 labs). Sealed tests untouched.
LOLO = leave-one-lab-out. Selective metrics at 85% coverage unless noted.

## Baseline (production: 1st derivative, window 9, logistic C=0.01)

- LOLO balanced accuracy, forced to answer: **0.901** (plain accuracy 0.954)
- Current rule (prob ≥ 0.62 and match ≥ 0.82): answers 86.3%, right 97.9%, 21 wrong answers; **unknowns given a named answer: 11.4%**

## E1. Literature band veto

Does the share of expected bands found separate right answers from wrong ones and unknowns?

| group | n | with_bands | mean_bands_found | share_below_60pct |
|---|---|---|---|---|
| right answers | 1098 | 1098 | 0.983 | 0.003 |
| wrong answers | 53 | 32 | 0.877 | 0.094 |
| unknowns (named) | 80 | 68 | 0.659 | 0.397 |

Current rule plus a veto (no answer if fewer than *min_bands* of the expected bands are found; classes with no band list are not vetoed):

| min_bands | answered | right_when_answered | wrong_answers | unknowns_named |
|---|---|---|---|---|
| 0 | 0.863 | 0.979 | 21 | 0.114 |
| 0.500 | 0.862 | 0.980 | 20 | 0.088 |
| 0.600 | 0.862 | 0.980 | 20 | 0.079 |
| 0.700 | 0.862 | 0.980 | 20 | 0.061 |
| 0.800 | 0.860 | 0.980 | 20 | 0.061 |

## E2–E3. Preprocessing and classifier

Sorted by LOLO balanced accuracy (forced). Selective columns use the model score alone.

| features | model | lolo_balanced | right_when_answered | wrong_answers | unknowns_named |
|---|---|---|---|---|---|
| deriv 2, win 21 | logistic C=0.01 | 0.906 | 0.982 | 18 | 0.202 |
| deriv 1, win 21 | logistic C=0.003 | 0.904 | 0.989 | 11 | 0.123 |
| deriv 1, win 15 | logistic C=0.01 | 0.903 | 0.982 | 18 | 0.158 |
| deriv 1, win 9 | logistic C=0.01 | 0.901 | 0.987 | 13 | 0.158 |
| deriv 1, win 21 | logistic C=0.01 | 0.899 | 0.986 | 14 | 0.140 |
| deriv 1, win 9 | logistic C=0.03 | 0.898 | 0.990 | 10 | 0.175 |
| deriv 1, win 15 | logistic C=0.03 | 0.896 | 0.979 | 21 | 0.175 |
| deriv 2, win 21 | logistic C=0.03 | 0.896 | 0.981 | 19 | 0.246 |
| deriv 1, win 9 | logistic C=0.1 | 0.892 | 0.992 | 8 | 0.272 |
| deriv 1, win 21 | logistic C=0.03 | 0.890 | 0.984 | 16 | 0.114 |
| deriv 2, win 21 | logistic C=0.1 | 0.885 | 0.973 | 26 | 0.325 |
| deriv 1, win 9 | kNN k=5 | 0.884 | 0.977 | 24 | 0.088 |
| deriv 1, win 21 | logistic C=0.1 | 0.883 | 0.981 | 19 | 0.132 |
| deriv 2, win 21 | logistic C=0.003 | 0.882 | 0.985 | 15 | 0.114 |
| deriv 1, win 15 | logistic C=0.1 | 0.882 | 0.981 | 19 | 0.211 |
| deriv 1, win 15 | logistic C=0.003 | 0.854 | 0.981 | 19 | 0.193 |
| deriv 1, win 9 | logistic C=0.003 | 0.852 | 0.983 | 17 | 0.132 |
| deriv 2, win 15 | logistic C=0.03 | 0.848 | 0.976 | 23 | 0.298 |
| deriv 2, win 15 | logistic C=0.003 | 0.827 | 0.976 | 23 | 0.202 |
| deriv 2, win 15 | logistic C=0.01 | 0.824 | 0.974 | 25 | 0.263 |
| deriv 2, win 15 | logistic C=0.1 | 0.821 | 0.976 | 23 | 0.333 |
| deriv 2, win 9 | logistic C=0.003 | 0.818 | 0.973 | 26 | 0.140 |
| deriv 2, win 9 | logistic C=0.01 | 0.784 | 0.974 | 25 | 0.175 |
| deriv 2, win 9 | logistic C=0.03 | 0.780 | 0.971 | 28 | 0.219 |
| deriv 2, win 9 | logistic C=0.1 | 0.776 | 0.974 | 25 | 0.246 |
| deriv 1, win 9 | SVM rbf C=10 | 0.732 | 0.954 | 45 | 0.377 |
| deriv 1, win 9 | SVM linear C=0.01 | 0.720 | 0.976 | 23 | 0.272 |

## E4. Which score best says "not sure"?

Same baseline model; each score thresholded to the same coverage.

| score | coverage | right_when_answered | wrong_answers | unknowns_named |
|---|---|---|---|---|
| model score | 0.750 | 0.999 | 1 | 0.053 |
| model score | 0.850 | 0.987 | 13 | 0.158 |
| library match | 0.750 | 0.964 | 31 | 0.167 |
| library match | 0.850 | 0.964 | 35 | 0.289 |
| margin (top1 - top2) | 0.750 | 0.999 | 1 | 0.061 |
| margin (top1 - top2) | 0.850 | 0.994 | 6 | 0.211 |
| min(rank score, rank match) | 0.750 | 0.986 | 12 | 0.070 |
| min(rank score, rank match) | 0.850 | 0.979 | 21 | 0.114 |
| min(rank score, rank match, bands) | 0.750 | 0.986 | 12 | 0.070 |
| min(rank score, rank match, bands) | 0.850 | 0.979 | 21 | 0.114 |

## E5. Augmentation (training copies with simulated baseline, ATR depth, shift and noise)

| augmentation | lolo_balanced | per_lab | right_when_answered | unknowns_named |
|---|---|---|---|---|
| none | 0.901 | frond 0.793, kedzierski 0.967, villegas 0.942 | 0.987 | 0.158 |
| 1 copy, all effects | 0.926 | frond 0.864, kedzierski 0.972, villegas 0.942 | 0.992 | 0.175 |
| 2 copies, all effects | 0.924 | frond 0.852, kedzierski 0.977, villegas 0.942 | 0.984 | 0.184 |
| 2 copies, no ATR effect | 0.923 | frond 0.852, kedzierski 0.975, villegas 0.942 | 0.980 | 0.175 |
| 2 copies, no shift | 0.893 | frond 0.774, kedzierski 0.964, villegas 0.942 | 0.989 | 0.167 |

## E6. Combined (85% coverage)

Sorted by wrong answers + unknowns named.

| augmentation | score | band_veto | right_when_answered | wrong_answers | unknowns_named |
|---|---|---|---|---|---|
| no augmentation | margin | 0.700 | 0.995 | 5 | 0.096 |
| no augmentation | model score | 0.700 | 0.988 | 12 | 0.088 |
| augmentation (1 copy) | min(rank score, rank match) | 0.700 | 0.981 | 19 | 0.070 |
| no augmentation | min(rank score, rank match) | 0.700 | 0.980 | 20 | 0.061 |
| no augmentation | margin | 0 | 0.994 | 6 | 0.211 |
| no augmentation | model score | 0 | 0.987 | 13 | 0.158 |
| augmentation (1 copy) | model score | 0.700 | 0.980 | 20 | 0.096 |
| augmentation (1 copy) | margin | 0.700 | 0.980 | 20 | 0.096 |
| no augmentation | min(rank score, rank match) | 0 | 0.979 | 21 | 0.114 |
| augmentation (1 copy) | min(rank score, rank match) | 0 | 0.980 | 20 | 0.140 |
| augmentation (1 copy) | margin | 0 | 0.982 | 18 | 0.184 |
| augmentation (1 copy) | model score | 0 | 0.978 | 22 | 0.167 |

## Baseline: most common LOLO confusions

| lab | true | predicted | n |
|---|---|---|---|
| villegas | PS | ABS | 16 |
| frond | PE | PE/PP blend | 13 |
| frond | Polyurethane | Other material | 5 |
| kedzierski | EVA | PE | 4 |
| frond | PVC | Other material | 2 |
| frond | Polyurethane | PET | 2 |
| kedzierski | PE | Rubber (filled) | 2 |
| kedzierski | PS | ABS | 2 |
| frond | PET | PVC | 1 |
| frond | PP | PE/PP blend | 1 |
| frond | Polyurethane | PS | 1 |
| kedzierski | Nylon (PA) | PE | 1 |
| kedzierski | PE | Cellulose | 1 |
| villegas | PE | EVA | 1 |
| villegas | PS | Polyurethane | 1 |


_Run time 127 s._
