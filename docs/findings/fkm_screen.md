# Fluoropolymer (FKM / PVDF / PTFE) band screen: E10, dev only

**Status:** `bandwise/fluoro.py` has bands PENDING_REVIEW (CLAUDE.md rule 7). It is not wired into `identify()` or the app, and it never changes the polymer answer. Script: `experiments/fkm_screen.py`. The sealed tests were not loaded.

## Rule
A spectrum is flagged "Possible fluoropolymer" when all three hold on the 0–1 cleaned spectrum (`core.clean`):
1. **Strong C–F:** a peak at 1140–1225 cm⁻¹ with height ≥ 0.90. This covers PTFE CF₂ stretches at about 1150/1210 and the PVDF/VDF band at 1171–1182.
2. **Weak C–H:** the maximum at 2840–3050 is ≤ 0.35. PTFE has no C–H, and VDF CH₂ stretches are weak.
3. **No carbonyl:** the maximum at 1680–1820 is ≤ 0.30. This veto separates esters, carbonates and acetates, which also absorb strongly near 1150–1250.

**Type hint:** a peak at 1400 ± 8 (CH₂ next to CF₂) means "VDF-containing (FKM or PVDF)". No C–H at all means "PTFE-like". Anything else is "type unclear". The screen does not separate FKM from PVDF.

## Result (dev, 1481 spectra, 3 labs; no fluoropolymer spectra exist in the open data)
| rule | false flags | what got flagged |
|---|---|---|
| C–F window maximum 1100–1250, plus C–H and C=O checks | 6 | Frond filled rubber 3 (silica ~1090), PU 2 (polyether ~1100), PVC 1 (1254) |
| C–F peak only | 22 | PC 8, PU 5, CA 3, other 3, PMMA 2, PS 1 |
| C–F peak + weak C–H | 17 | PC 8, PU 5, CA 3, PS 1 |
| **C–F peak + weak C–H + no C=O (shipped)** | **0** | none (Frond 0/185, Kedzierski 0/936, Villegas 0/360) |

There is a wide margin. The C–F cutoff can drop from 0.90 to 0.60 with no dev flags, and at 0.50 two appear (1 PU, 1 PVC). Requiring a true peak, rather than the window maximum, removed all 6 window-edge flags.

**Sensitivity is not measured.** It was checked only on synthetic PTFE-like and VDF-like spectra (both flagged, with the right hint), plus a unit test.

## Limits
- There are no real FKM, PVDF or PTFE spectra, so a failure on real compounds is possible. Carbon-black-filled FKM can have a sloped baseline in ATR, and `clean()` removes only an offset, not a slope.
- FKM types beyond VDF–HFP, such as TFE/propylene (FEPM) or perfluoroelastomer (FFKM), may show more C–H or no 1400 band. They would get "type unclear" or "PTFE-like".
- Silicone oil release agents on FKM O-rings (Harrick/AZoM application note) add Si–O bands near 1020 and 800. They don't affect the rule, but they may confuse the rubber screen.

## Sources (band positions only)
- PTFE CF₂ asymmetric and symmetric stretches at about 1210 and 1150 cm⁻¹, overlapping a C–C band near 1240: PTFE thin-film ATR-FTIR review, https://pmc.ncbi.nlm.nih.gov/articles/PMC6835360 (open access). **Read from a search excerpt only; the host was blocked here.**
- PVDF bands common to the α, β and γ phases at 876–885, 1067–1075, 1171–1182 and 1398–1404 cm⁻¹: Cai et al., *RSC Adv.* 2017, 7, 15382, doi:10.1039/C7RA01267E (open access). **Read from a search excerpt only.** The sources disagree on assignments. A PVDF patent gives 1180 as CF₂ stretch and 1401 as CH₂ deformation next to CF₂, while another source gives 1407 as C–F stretch and 1182 as C–C. **Flagged for Michael.**
- FKM types told apart by bands at 1397 and 1428 cm⁻¹: Nascimento et al., *J. Elastomers Plast.* 2024, doi:10.1177/00952443241283941. Abstract only; open-access status unknown.

## For Michael
1. Are the thresholds and the 1400 hint band acceptable as PENDING_REVIEW chemistry?
2. Should the flag appear in the app next to "Not sure" and the rubber screen (follow-up queued)?
