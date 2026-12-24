# E7. Shift-only augmentation (dev data only)

Question: do training copies shifted by a random +-s cm-1 (no baseline, ATR or noise effects) help, without making the
selective metrics of E6 worse? Same protocol as experiments/run.py: leave-one-lab-out, hidden "other material" groups
and dev PMMA/AFL as unknowns, every "not sure" score compared at equal (85%) coverage. The library used for `match`
is always the un-augmented training spectra.

Dev spectra: 1481. Coverage for selective metrics: 85%.

## Forced-answer LOLO balanced accuracy

| augmentation | seed | lolo_balanced | per_lab |
|---|---|---|---|
| none | - | 0.901 | frond 0.793, kedzierski 0.967, villegas 0.942 |
| 1 copy, ±4 | 1 | 0.922 | frond 0.852, kedzierski 0.972, villegas 0.942 |
| 1 copy, ±4 | 2 | 0.924 | frond 0.852, kedzierski 0.977, villegas 0.942 |
| 2 copies, ±4 | 1 | 0.922 | frond 0.852, kedzierski 0.972, villegas 0.942 |
| 1 copy, ±2 | 1 | 0.912 | frond 0.823, kedzierski 0.972, villegas 0.942 |

## Selective metrics at equal coverage

| augmentation | seed | score | band_veto | right_when_answered | wrong_answers | unknowns_named |
|---|---|---|---|---|---|---|
| none | - | margin | 0 | 0.994 | 6 | 0.202 |
| none | - | margin | 0.700 | 0.995 | 5 | 0.096 |
| none | - | model score | 0 | 0.987 | 13 | 0.158 |
| none | - | model score | 0.700 | 0.988 | 12 | 0.088 |
| none | - | min(rank score, rank match) | 0 | 0.979 | 21 | 0.114 |
| none | - | min(rank score, rank match) | 0.700 | 0.980 | 20 | 0.061 |
| 1 copy, ±4 | 1 | margin | 0 | 0.993 | 7 | 0.219 |
| 1 copy, ±4 | 1 | margin | 0.700 | 0.994 | 6 | 0.132 |
| 1 copy, ±4 | 1 | model score | 0 | 0.987 | 13 | 0.184 |
| 1 copy, ±4 | 1 | model score | 0.700 | 0.984 | 16 | 0.114 |
| 1 copy, ±4 | 1 | min(rank score, rank match) | 0 | 0.980 | 20 | 0.114 |
| 1 copy, ±4 | 1 | min(rank score, rank match) | 0.700 | 0.981 | 19 | 0.070 |
| 1 copy, ±4 | 2 | margin | 0 | 0.990 | 10 | 0.228 |
| 1 copy, ±4 | 2 | margin | 0.700 | 0.986 | 14 | 0.132 |
| 1 copy, ±4 | 2 | model score | 0 | 0.978 | 22 | 0.193 |
| 1 copy, ±4 | 2 | model score | 0.700 | 0.980 | 20 | 0.123 |
| 1 copy, ±4 | 2 | min(rank score, rank match) | 0 | 0.980 | 20 | 0.132 |
| 1 copy, ±4 | 2 | min(rank score, rank match) | 0.700 | 0.981 | 19 | 0.070 |
| 2 copies, ±4 | 1 | margin | 0 | 0.985 | 15 | 0.219 |
| 2 copies, ±4 | 1 | margin | 0.700 | 0.985 | 15 | 0.149 |
| 2 copies, ±4 | 1 | model score | 0 | 0.985 | 15 | 0.184 |
| 2 copies, ±4 | 1 | model score | 0.700 | 0.981 | 19 | 0.123 |
| 2 copies, ±4 | 1 | min(rank score, rank match) | 0 | 0.980 | 20 | 0.140 |
| 2 copies, ±4 | 1 | min(rank score, rank match) | 0.700 | 0.981 | 19 | 0.079 |
| 1 copy, ±2 | 1 | margin | 0 | 0.991 | 9 | 0.211 |
| 1 copy, ±2 | 1 | margin | 0.700 | 0.993 | 7 | 0.123 |
| 1 copy, ±2 | 1 | model score | 0 | 0.990 | 10 | 0.193 |
| 1 copy, ±2 | 1 | model score | 0.700 | 0.989 | 11 | 0.114 |
| 1 copy, ±2 | 1 | min(rank score, rank match) | 0 | 0.980 | 20 | 0.123 |
| 1 copy, ±2 | 1 | min(rank score, rank match) | 0.700 | 0.981 | 19 | 0.061 |


_Run time 394 s._
