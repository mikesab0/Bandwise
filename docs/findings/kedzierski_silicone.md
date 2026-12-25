# Silicone hiding in Kedzierski "Other material"?

Nightly 2026-12-25. Dev (training) data only; no sealed test spectra loaded. Reproduce with
`python experiments/kedzierski_silicone.py --plot <dir>`. The plot is not committed because it is drawn from third-party
spectra; the script regenerates it.

## Short answer
**2 of the 8 are clearly silicone (PDMS). The other 6 are not.**

| spectrum | Kedzierski group | verdict | why |
|---|---|---|---|
| M23_080614_315_TM0023E12 | U2 | **clearly silicone** | sharp 1256, Si–O–Si doublet (1008 + shoulder ~1080), strong 788, CH₃ 2964 with almost no CH₂, no C=O |
| M4_030614_315_TM0011C8 | U2 | **clearly silicone** | same pattern: 1256, 1008/~1080, 784, CH₃ only |
| M14_060614_315_TM0008E11 | M2 | not silicone | band at **1264** (not 1258), strong CH₂ 2918/2850, ester C=O 1728, nothing at 1000–1100 or 790 |
| M14_060614_500_TM0004E8 | M2 | not silicone | same material as above |
| M204_300914_2_TM0032A2 | M2 | not silicone | same |
| M204_300914_500_TM0032F12 | M2 | not silicone | same |
| M204_300914_500_TM0033A6 | M2 | not silicone | same |
| M14_060614_500_TM0004E9 | PEL | not silicone | strong broad band peaking at 1012, but **no Si–CH₃ at 1258** and no 790; PE-like CH₂ bands and C=O 1728. Si–O without Si–CH₃ points to an inorganic silicate (filler or mineral), not silicone. Unclear what it is overall. |

**Not done tonight:** the comparison with the Primpke 2018 silicone references. This session's network blocked the
publisher's supplement (static-content.springer.com), so the references could not be downloaded. The script adds a
`cos_silicone_ref` column by itself once `.cache/rubber/rubber_primpke.npz` exists (any normal `python -m bandwise.train`
creates it). The two clear cases are textbook PDMS, so I don't expect the references to change these verdicts.

## What was measured
Heights are local peaks in `clean()` units (0–1) above a straight baseline. Bands and windows:
Si–CH₃ 1250–1270 (and its position and width), Si–O–Si 1000–1100, Si–C / Si–CH₃ rock 780–820, CH₃ 2962 vs CH₂ 2918.
Rule-outs: C=O 1700–1745, PVC CH₂ bend 1427 (PVC has a band at 1254). Verdict rule, set before looking at the 8:
all four silicone bands, a sharp 1258 (position 1254–1266, width ≤ 24 cm⁻¹), no C=O and no 1427 → clearly silicone.

| spectrum | 1258 h (pos) | Si–O–Si h | ~790 h | CH₃ 2962 / CH₂ 2918 | C=O |
|---|---|---|---|---|---|
| M23_…TM0023E12 | 0.41 (1256) | 0.90 | 0.92 | 0.10 / 0.02 | 0.00 |
| M4_…TM0011C8 | 0.38 (1256) | 0.83 | 0.89 | 0.09 / 0.01 | 0.01 |
| 5 × M2 (range) | 0.17–0.24 (1264) | 0.00–0.03 | ≤ 0.01 | ~0.09 / 0.75–0.83 | 0.50–0.76 |
| M14_…TM0004E9 (PEL) | 0.10 (1264) | 0.48 (1012) | 0.08 | 0.10 / 0.60 | 0.54 |

Robustness: band threshold 0.05 / 0.10 / 0.15 / 0.20 → the two U2 keep all 4 bands at every threshold; the M2/PEL spectra
show 0–1 bands (PEL reaches 3 only at 0.05). Across all 1,481 dev spectra, only these two have all four bands.
One more M2 spectrum (M204_300914_2_TM0032B3) gets "unclear" by the rule, but it is the same ester material as the other
M2s (strong C=O 1736, CH₂-dominated); it is not silicone either.

## Why the first check flagged 8
The app's `explain()` ticks a band if *any* small peak (prominence 0.015) lies within ±12 cm⁻¹. For the M2 spectra:
the CH₃ shoulder at 2956 of a CH₂ polymer counts as "2962", the ester band at 1264 counts as "1258", and small peaks at
1008 and 780 count as Si–O–Si and Si–C. So 4 of 5 "silicone bands" were found in a long-chain ester. Meanwhile the real
PDMS spectra have their 1080 band only as a shoulder, so `explain()` marks it missing. The band tick-list is not
specific enough to rule a material *in*. A follow-up task is added to the queue.

## What the M2 material probably is (not verified)
Strong CH₂ 2918/2850 and a 716/730 rock, ester C=O ~1730, a sharp series of bands 1170–1350 (the CH₂ wagging progression
of crystalline long chains), and a pair at 1540/1576 (carboxylate COO⁻, as in metal stearates). That pattern fits a wax or
fatty-acid ester with a stearate, not a plastic. Michael may know better; it stays "Other material" for now.

## Decision for Michael
**Relabel the 2 clear U2 spectra as "Silicone rubber" in training (yes/no)?** Things to weigh:
- The main model has no silicone class. Two spectra from one lab cannot make a validated class (LOLO needs a second lab;
  FLOPP-e SR_1 is a sealed test and must stay one).
- Two realistic options: (a) take them out of "Other material" and add them to the rubber reference screen as extra
  silicone references (Kedzierski license is "not stated", already used for training, so no new licence risk); or
  (b) leave them as "Other material", which already gives the right behaviour (not a named plastic).
- Any relabel is recorded in `docs/MODEL_CARD.md` with this evidence (rule 3). Tests are not touched.

## Sources
- Band positions: Launer P.J., Arkles B. (2013) *Infrared Analysis of Organosilicon Compounds: Spectra-Structure
  Correlations*, in Silicon Compounds: Silanes & Silicones, Gelest. Free copy:
  https://www.gelest.com/wp-content/uploads/5000A_Section1_InfraredAnalysis.pdf (already in `core.BAND_SOURCES`; the
  positions used are those already in `core.BANDS["Silicone rubber"]`; no change to BANDS). The gelest.com host was
  blocked in tonight's session, so the PDF was not re-read.
- Data: Kedzierski M. et al. (2019) *Chemosphere* 234:242. doi:10.1016/j.chemosphere.2019.05.113
