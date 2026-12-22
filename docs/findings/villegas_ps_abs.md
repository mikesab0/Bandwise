# Villegas "PS" predicted ABS (16 dev spectra)

Nightly 2026-12-22. Dev data only, no sealed test spectra loaded. Reproduce with `python experiments/villegas_ps_abs.py --plot <dir>`.
The plot is not committed because it is drawn from third-party spectra. The script regenerates it.

## Short answer
**This is a label problem, not a model problem.** All 16 Villegas-Camacho 2024 (C4) spectra labeled PS that the
leave-one-lab-out model calls ABS show a clear nitrile C≡N band at about 2237 cm⁻¹ and the trans-1,4-butadiene band at about 966 cm⁻¹.
None of the 43 Villegas PS spectra the model calls PS show a nitrile band. A styrenic with both bands is ABS, so the model's answer is chemically right.

## What was measured
Baseline LOLO fold with Villegas held out: logistic regression, C = 0.01, 1st derivative, window 9, trained on Frond + Kedzierski dev.
Band height is the local peak in `clean()` units (0–1) above a straight baseline drawn ±30 cm⁻¹ around the band.

| group | n | C≡N 2237 | trans-butadiene 966 | ~911* | ring 1493 | ring 698 | C=O ~1730 |
|---|---|---|---|---|---|---|---|
| Villegas PS → predicted ABS | 16 | **0.044** | **0.081** | 0.069 | 0.146 | 0.770 | 0.035 |
| Villegas PS → predicted PS | 43 | 0.005 | 0.030 | 0.078 | 0.276 | 0.698 | 0.006 |
| Kedzierski PS | 63 | 0.000 | 0.002 | 0.060 | 0.194 | 0.878 | 0.011 |
| Frond PS | 14 | 0.000 | 0.012 | 0.032 | 0.140 | 0.862 | 0.010 |
| Frond ABS (the only ABS references in dev) | 14 | **0.041** | **0.107** | 0.061 | 0.114 | 0.807 | 0.035 |

Medians. Fraction with a C≡N band > 0.02: Villegas PS→ABS **16/16**, Villegas PS→PS 0/43, Kedzierski PS 0/63, Frond PS 0/14, Frond ABS 13/14.
In the full raw Villegas PS file, 99% of non-nitrile spectra stay below 0.019, and the nitrile group ranges from 0.031 to 0.068. A blank window at 2290 cm⁻¹ reads about 0 in the nitrile group, so the 2237 band is not noise.

\*The ~911 band is **not diagnostic**. Plain PS has its own band near 906 cm⁻¹, which overlaps the 1,2-vinyl wag, and all PS groups show it.

Plot description (3 panels, median spectra per group):
1. **Full range:** all five groups share the PS skeleton (3025, 1601, 1493, 1452, 756, 698). The Villegas PS→ABS median and the Frond ABS median nearly overlap.
2. **2150–2330 cm⁻¹:** a sharp peak at 2237–2240 appears in Villegas PS→ABS (about 0.045 above baseline) and Frond ABS (about 0.035). The other three groups are flat apart from noise.
3. **860–1020 cm⁻¹:** a distinct 966 peak appears in Villegas PS→ABS and Frond ABS. It is weak or absent in the PS groups. All groups show the ~906–911 band.

## Model behaviour
- Median top1–top2 margin is 0.37 for the 16, against 0.92 for correctly called Villegas PS. Under the E6 margin cutoff proposed in PR #1 (0.42), 14 of 16 would be "Not sure" and 2 would be called ABS (margins 0.33–0.47, measured on this baseline fold, not PR #1's exact model). That is a sensible outcome given the conflicting label.
- Library match: best PS reference 0.988, best ABS reference 0.995. Library matching also prefers ABS (rule 4).
- Kedzierski PS → ABS (2 spectra, listed in `experiments/RESULTS.md`) is **different**. No Kedzierski PS spectrum has a nitrile band, so those 2 are real model errors. An ABS answer should probably require the nitrile band; see the follow-up task.

## Scale in the source file
- The raw Villegas C4 file has 500 spectra labeled PS. 183 already fail the PS chemistry check: they show PP's 1376 band and lack the ring bands (README finding). Of the 317 that pass, **157 show the nitrile band**.
- After removing exact duplicates, 43 of 145 passing spectra show it. They form **one tight spectral cluster** (average-linkage correlation distance < 0.02), so they are probably one physical item or lot measured repeatedly, not many independent ABS objects.
- The Villegas PS class therefore looks like a mix of three materials: real PS, ABS (about 30% of unique passing spectra) and a PP-like material.

## What-if on dev (baseline model, LOLO, decision support only)

| training labels | LOLO balanced acc. | Frond | Kedzierski | Villegas | wrong at 85% coverage (margin) |
|---|---|---|---|---|---|
| as is | 0.901 | 0.793 | 0.967 | 0.942 | 6 |
| relabel the 16 as ABS | 0.923 | 0.808 | 0.967 | 0.995 | 6 |
| drop the 16 from training | 0.918 | 0.793 | 0.967 | 0.994 | 5 |

Caveats: the Villegas gain is partly circular, because the relabeled spectra are the ones the model got "wrong". The Frond gain (0.793 → 0.808) is the honest part: it comes from a second ABS source in training. That source is one cluster of near-identical spectra, so it is thin evidence.

## Recommendation (decision for Michael)
Relabel the nitrile-bearing Villegas "PS" training spectra as **ABS** (in `data.py`, recorded in `MODEL_CARD.md` with this evidence, per rule 3). Use the criterion "C≡N band at 2237 > 0.02 **and** 966 band present", not the model's prediction.
If you are not comfortable calling it ABS without seeing the sample (SAN blended with HIPS would look similar), **drop** them from training instead. That gives nearly the same gain without asserting a new label. Villegas is dev and training data only, so no test label changes either way.

## Chemistry note and sources
- C≡N stretch of the acrylonitrile unit near 2237–2240 cm⁻¹. Butadiene trans-1,4 =C–H wag near 966 cm⁻¹ and 1,2-vinyl near 911 cm⁻¹. Styrene ring bands as for PS. These match the existing `core.BANDS["ABS"]` entries, which cite Socrates (2001). No band changes are proposed.
- HIPS (PS + polybutadiene) has the 966 band without 2237. SAN has 2237 without 966. ABS has both.
- Open-access source: Mitchell G. et al. (2013) *Heritage Science* 1:28, doi:10.1186/2050-7445-1-28, an ATR-FTIR band table for historical polymers including ABS. It turned up in a search, but this session's network policy blocked the publisher's site, so Michael should check the exact positions in its Table 2.
