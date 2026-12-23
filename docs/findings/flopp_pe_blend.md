# FLOPP "PE" predicted "PE/PP blend" (13 dev spectra)

Nightly 2026-12-23. Dev data only, no sealed test spectra loaded. Reproduce with `python experiments/flopp_pe_blend.py --plot <dir>`.
The plot is not committed because it is drawn from third-party spectra. The script regenerates it.

## Short answer
**This is a model problem, not a label problem.** The 13 FLOPP PE spectra show no polypropylene: none has the isotactic-PP
helix bands at 1167, 997 or 841 cm⁻¹, and their 1378 band is as weak as ordinary Kedzierski PE. The cause sits in the
**training class**: 21 of the 49 Kedzierski "R" spectra that make up "PE/PP blend" also lack PP helix bands and look like PE
with a small CH₃ band. A PE spectrum from a new lab can therefore land in "blend" with no PP evidence at all.
**Recommendation:** the blend class should need PP evidence, not only a 1378 band.

## What was measured
Baseline LOLO fold with Frond held out: logistic regression, C = 0.01, 1st derivative, window 9, trained on Kedzierski + Villegas dev.
Band height is the local peak in `clean()` units (0–1) above a straight baseline. 1378 uses a tight window (±3, baseline ±22 cm⁻¹)
because the PE CH₂ wag at 1368 is only 10 cm⁻¹ away; `r1378/1368` is the raw height ratio, which needs no baseline.

| group | n | CH₃ 1378 | 1378/1368 | PP 1167 | PP 997 | PP 841 | ≥2 of 3 PP helix bands |
|---|---|---|---|---|---|---|---|
| FLOPP PE → predicted blend | 13 | 0.012 | 1.01 | 0.000 | −0.001 | −0.001 | **0 / 13** |
| FLOPP PE → predicted PE | 5 | 0.001 | 0.87 | 0.001 | −0.003 | −0.001 | 0 / 5 |
| Villegas LDPE | 60 | 0.020 | 1.08 | 0.002 | 0.004 | −0.002 | 0% |
| Villegas HDPE | 60 | 0.005 | 1.01 | 0.004 | 0.000 | −0.004 | 0% |
| Kedzierski PE | 362 | 0.014 | 1.04 | 0.006 | 0.002 | −0.002 | 2% (6) |
| Kedzierski "R" (= blend class) | 49 | 0.183 | 1.62 | 0.035 | 0.014 | 0.024 | **57% (28)** |
| Kedzierski PP | 195 | 0.524 | 1.70 | 0.111 | 0.055 | 0.110 | 100% |
| FLOPP PP | 19 | 0.618 | 2.40 | 0.097 | 0.044 | 0.082 | 100% |

Medians. "PP helix band" = local height > 0.02. Threshold sensitivity (0.01 / 0.02 / 0.03 / 0.05): FLOPP PE stays at 0/18 at
every threshold, FLOPP PP at 19/19 up to 0.03 (16/19 at 0.05), and "R" with PP evidence goes 31 / 28 / 24 / 14 of 49.

**The two halves of "R":**

| Kedzierski "R" | n | CH₃ 1378 | 1378/1368 | PP 1167 | PP 841 | best library match to PE | to PP |
|---|---|---|---|---|---|---|---|
| with PP helix bands | 28 | 0.255 | 1.66 | 0.054 | 0.056 | 0.917 | 0.964 |
| without | 21 | 0.055 | 1.50 | 0.005 | 0.000 | **0.986** | 0.816 |

The 21 without helix bands have a 1378 band about 3× stronger than LDPE but no other PP band. That fits a heavily branched PE
(LLDPE/VLDPE, or an ethylene copolymer with short branches) or PE with only a trace of PP. It does not show a PE/PP blend clearly.
Both halves come from the same sample-ID families (M14, M209, M8…), so the split is per particle, not per batch.

Plot description (3 panels, median spectra per group):
1. **Full range:** FLOPP PE (both groups), Villegas LDPE and HDPE overlap almost exactly. "R" sits between PE and FLOPP PP.
2. **1320–1500 cm⁻¹:** FLOPP PE → blend is flat at 1378 and near the HDPE trace. "R" shows a clear 1376 peak about one third as high as PP's.
3. **800–1200 cm⁻¹:** PP shows sharp 1167, 997, 973 and 841. "R" shows them weakly. All PE groups, including the 13, are flat.

## Model behaviour
- Median top1–top2 margin is 0.24 for the 13 (0.42 for the 5 called PE). All 13 margins are 0.05–0.32, so under the E6 margin cutoff of 0.42 (PR #1) all 13 would be "Not sure", not wrong. That is a better outcome but still not "PE".
- **Library matching gets all 13 right** (rule 4): the nearest reference is PE for 13/13 (median 0.985 against 0.979 for the best blend reference).
- `explain(..., "PP")` finds a "1376" peak in 10/13 of these PE spectra, because peak picking catches the PE 1368 CH₂ wag within ±12 cm⁻¹. The ±12 tolerance cannot tell 1368 from 1378, so 1376 is **not** a usable PP test on its own. "PE/PP blend" also has no entry in `BANDS`, so the E6 band check (PR #1) never vetoes a blend answer.

## What-if on dev (baseline model, LOLO, decision support only)

| rule | LOLO bal. acc. | Frond | Kedzierski | Villegas | FLOPP PE → blend | blend answers (all wrong in LOLO) |
|---|---|---|---|---|---|---|
| as is | 0.901 | 0.793 | 0.967 | 0.942 | 13 | 14 |
| A: answer "blend" only with ≥2 of 1167/997/841, else the next class | 0.931 | 0.884 | 0.967 | 0.942 | 0 | 1 |
| B: drop the 21 "R" without PP helix bands from training | 0.931 | 0.884 | 0.967 | 0.943 | 0 | 1 |

Caveats:
- **LOLO cannot score the blend class at all.** All blend spectra come from Kedzierski, so in every fold a blend answer is wrong by definition. Neither rule can show that it keeps real blends; we only know that rule A keeps 28/49 Kedzierski "R" eligible.
- The Frond gain is measured on the same 13 spectra that prompted the check, so it is partly circular. The rule itself came from the chemistry (PP helix bands), and its threshold of 0.02 was the one used in the 2026-12-22 ABS study, not tuned here. FLOPP PE is 0/18 at any threshold.
- Jung "Mixture" (sealed test) is not touched. The model card says 30 of its 39 are called blend. That may change under either rule, and that change can only be reported as "re-scored, tests already seen".

## Recommendation (decision for Michael)
Prefer **rule A**: answer "PE/PP blend" only when at least 2 of the PP helix bands (1167, 997, 841 cm⁻¹) are present. Otherwise
fall back to the next class. This could be a `BANDS["PE/PP blend"]` entry used by the E6 band check, marked `PENDING_REVIEW`.
It changes no labels. Rule B (drop the 21) gives the same dev result but removes training data on a judgment that the
spectra are not blends. A third option is to relabel those 21 as PE, which would assert that they are PE without seeing the particles.

## Chemistry note and sources
- 1378 cm⁻¹ is the CH₃ symmetric ("umbrella") deformation. It appears in PP **and** in branched PE (LDPE/LLDPE chain ends and short branches). PE also has CH₂ wagging bands at about 1368 and 1352 cm⁻¹, so a weak 1378 alone is not evidence of PP.
- 1167, 997 (998), 973 and 841 cm⁻¹ come from isotactic PP's 3₁ helix (coupled CH₃ rock / C–C stretch). 997 and 841 are regularity bands of the helix, and 973 is present even in less ordered PP. Branched PE does not have them, so they are the specific test for PP in a PE matrix. Sources: Socrates (2001), already cited in `core.BAND_SOURCES`, and the PP entry in `core.BANDS`.
- Open-access source: Jung M.R. et al. (2018) *Mar. Pollut. Bull.* 127:704–716, doi:10.1016/j.marpolbul.2017.12.061 (the Jung test-set paper). It treats HDPE vs LDPE vs PE/PP mixtures with ATR-FTIR and gives a step-by-step guide. This session could reach only its abstract (the NOAA repository host was blocked), so Michael should check which bands its guide uses before any `BANDS` change.
