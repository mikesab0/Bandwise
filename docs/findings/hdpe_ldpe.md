# HDPE vs LDPE inside PE (E8, dev only)

Script: `experiments/pe_subtype.py` (numbers in `experiments/pe_subtype.json`). Sealed tests are dropped before
any feature is computed. No model, label or `BANDS` change.

## The blocker: only one dev lab names a subtype

| Dev group | PE spectra | Subtype label |
|---|---|---|
| Villegas HDPE / LDPE | 60 / 60 | yes |
| Kedzierski PE / PEF (film) | 228 / 134 | no |
| FLOPP (De Frond) PE | 18 | no |

The only other source with HDPE/LDPE labels is Jung 2018, a sealed test. A leave-one-lab-out score for the subtype
step therefore **cannot be computed on dev data**. The ship condition ("beats always uncertain, scored LOLO") cannot
be met, so nothing was shipped. PE subtype stays "type uncertain" (the current behaviour).

## Band features (no fitted parameters)

Second-derivative band depths on the 4 cm⁻¹ grid (Savitzky–Golay, window 7):

- **CH₃ index** = depth at 1376–1380 (CH₃ symmetric bend of short-chain branches) / depth at 1460–1468 (CH₂ bend).
- **730/720** = CH₂ rocking doublet; the 730 component comes from the orthorhombic crystal.
- **Carbonyl index** = depth at 1700–1730 / depth at 1460–1468 (oxidation).

Medians (quartiles in the JSON):

| Group | CH₃ index | 730/720 | Carbonyl |
|---|---|---|---|
| Villegas HDPE | 0.000 | 0.188 | 0.077 |
| Villegas LDPE | 0.049 | 0.000 | 0.126 |
| Kedzierski PE | 0.055 | 0.000 | 0.073 |
| Kedzierski PEF | 0.060 | 0.000 | 0.044 |
| FLOPP PE | 0.048 | 0.078 | 0.001 |

**Within Villegas** (upper bound only: one lab, near-identical repeats), LDPE vs HDPE AUC is **1.00 for the CH₃
index**. A full-spectrum logistic model on a random 5-fold split also scores 1.00. That is the near-duplicate effect that
CLAUDE.md rule 2 warns about, so it says nothing about other labs. The 730/720 ratio also separates Villegas (AUC 0.04,
i.e. 0.96 in the HDPE direction), but it is 0 for every Kedzierski spectrum. The doublet is not resolved there, so the
feature does not transfer.

## Would a Villegas-set cut transfer?

Cut on the CH₃ index at the midpoint of the Villegas medians (0.024), then applied to the unlabeled labs. This is a
description, not accuracy, because there is no truth:

| Group | Would say HDPE | Would say LDPE |
|---|---|---|
| Kedzierski PE | 7.5% | 92.5% |
| Kedzierski PEF | 9.7% | 90.3% |
| FLOPP PE | 33.3% | 66.7% |

Two confounds were checked:

- **Resolution.** Villegas is high resolution, Kedzierski/FLOPP low. Blurring Villegas with a Gaussian line shape up to
  16 cm⁻¹ FWHM leaves the AUC at 1.00. At most 5% of HDPE crosses the cut (1.7% at 8–12 cm⁻¹). So low resolution alone
  does not fake a CH₃ band.
- **Oxidation.** Jung et al. (2018) report that weathered HDPE gains CH₃ groups from chain scission, so ATR-FTIR was
  right for over 80% of HDPE but under 40% of items first called LDPE. In unlabeled dev PE, the CH₃ index barely tracks
  the carbonyl index (Spearman 0.06). This is weak evidence, because the second-derivative carbonyl depth is a crude
  index. Villegas LDPE (consumer items) shows a carbonyl median of 0.126, which suggests additives or the measure itself
  add noise.

The 92% "LDPE" share for Kedzierski fragments cannot be checked here. It may be real (films and bags dominate beach
debris) or the weathering effect above.

## Recommendation

1. Do not ship a PE subtype output yet. Keep "type uncertain" with the confirmatory test (DSC: HDPE melts about
   130–135 °C, LDPE about 105–115 °C; typical textbook values, uncited here, for Michael to confirm).
2. If a subtype is wanted later, use the **CH₃ index** as a transparent band rule, not a second-stage classifier:
   one cited band, resolution-robust in this check, and it explains itself in the app.
3. Validation needs a **second subtype-labeled lab** that is not a sealed test. Candidates: microplastiX SpecDB (labels
   unknown, host blocked here) and Open Specy HDPE/LDPE entries (license per contributing lab). Queued.

## Sources

- Jung M.R. et al. (2018) *Mar. Pollut. Bull.* 127:704–716, doi:10.1016/j.marpolbul.2017.12.061. Accepted manuscript,
  open access: https://repository.library.noaa.gov/view/noaa/62799. Reports the CH₃ band at 1377 cm⁻¹ for LDPE vs HDPE,
  the weathering false positive, and a stepwise guide (78% of ingested PE identified). Read from the abstract and search
  summaries only; the full text was not reachable from this session.
