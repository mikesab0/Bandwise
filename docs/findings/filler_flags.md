# Filler flags: calcium carbonate, talc, silica (E9, dev only)

Date: 2027-01-01. Script: `experiments/filler_flags.py`. Code: `bandwise/fillers.py` (not wired into `identify()` or the app).
Sealed tests were not loaded. **All filler bands are PENDING_REVIEW** (CLAUDE.md rule 7).

## Bands used
| Filler | Band (cm⁻¹) | Assignment | Role | Source |
|---|---|---|---|---|
| Calcium carbonate | 1420 ±25 | CO₃ asym. stretch ν3, broad | support | Minerals 2020, 10(7), 628 (MDPI, OA): ν3 ~1425 [S] |
| | 875 ±6 | CO₃ out-of-plane bend ν2 | **key** | same: ν2 875 [S] |
| | 712 ±5 | CO₃ in-plane bend ν4 | support | same: ν4 712 [S] |
| Talc | 3676 ±6 | Mg₃–OH stretch, sharp | **key** | US 7,794,625: 3678 [S] |
| | 1015 ±12 | Si–O–Si stretch | support | FAO/JECFA talc monograph ~1015 (https://www.fao.org/4/W6355E/w6355e13.htm) [S]; US 7,794,625: 1018 [S] |
| Silica (off) | 1090 ±30 | Si–O–Si asym. stretch, broad | key | 1250–950 region; ~1063 in one source, shifts lower in filled rubber [S?] |
| | 800 ±12 | Si–O–Si sym. stretch | key | ~795 [S?] |

[S] = from search excerpts; the full text could not be fetched here (mdpi.com, thermofisher.com and PMC are blocked). [S?] = no primary OA source confirmed.
**Disagreement:** calcite ν3 is reported anywhere from ~1410 to ~1450 cm⁻¹ (sample, Mg content, particle size), so I used a ±25 window instead of choosing one value. Talc's Mg–O–Si band at 669 and all bands below 680 are off the grid.

**Rule:** every band must appear as a peak. A *key* band must also not lie within 10 cm⁻¹ of one of the polymer's own `BANDS`. Without this check the screen would flag PET (872 aromatic C–H) and every PVC (1427). 712 is only *support* because PE/EVA's 719 CH₂ rock would otherwise hide calcite in PE, a common filled grade.

## Result (dev, 1481 spectra)
No open dataset labels fillers, so **sensitivity cannot be measured**. Flags on classes assumed unfilled are an upper bound on false flags.

| Rule | CaCO₃ flags | Talc | Silica | Any enabled flag: Frond / Kedzierski / Villegas |
|---|---|---|---|---|
| naive (no claiming) | 59 | 0 | 379 | 4.3% / 0.4% / 13.1% |
| all bands unclaimed | 8 | 0 | 295 | 2.2% / 0.4% / 0.0% |
| **roles (shipped in module)** | **58** | 0 | 295 (off) | 3.8% / 0.4% / 13.1% |

- **Villegas PVC: 47 of 60 flagged as CaCO₃.** They show a strong 872 band (median 0.60 of the max) plus 712 and a broad ~1416 band, with no PVC band to explain 872. Rigid PVC is often heavily calcite-filled, so these are probably **true** flags. It also means the model may have learned "872 band ⇒ PVC" from one lab (follow-up queued).
- The other 11 flags: FLOPP_PE_7, FLOPP_PE_16, FLOPP_PP_9, FLOPP_PP_25, FLOPP_PU_16, FLOPP_PVC_23, FLOPP_R_3; Kedzierski CA SA_160418_NA_14/18/54 and PPL M28_260614_500_TM0049A6. Not verified; CaCO₃ in cellulose acetate would be unusual.
- **PE: 2 of 500 flagged** (both Frond). PET: 0 of 85.
- **Talc: 0 flags.** Either no dev spectrum has the sharp 3676 band or the peak picker misses it. Sensitivity unknown.
- **Silica is not usable by peak presence.** It fires on 224/274 PP spectra, because PP has its own bands near 1100 and 808 that are not in `BANDS`, and on only 7/15 Frond "Rubber (filled)" spectra. It is kept in the table but disabled (`ENABLED`).

## Recommendation
Show CaCO₃ (and talc) as a side note, "possible filler: calcium carbonate (875, 712, ~1420)", never as a change to the polymer answer. Do this only after Michael confirms the bands and looks at 5 of the Villegas PVC flags.
