# Villegas PVC audit: 185 training spectra fail the PVC chemistry check

**Date:** 2026-12-27 (nightly agent). **Data:** dev only. Villegas-Camacho 2024 (C4) "PVC" raw rows, compared against Kedzierski and dev Frond references. No Jung or FLOPP-e spectra were loaded.
**Script:** `python experiments/villegas_pvc.py`. Plots go to `build/findings/villegas_pvc.png` and a per-spectrum table to `build/findings/villegas_pvc_groups.csv`; neither is committed.
**Status:** findings only. No label, model, `BANDS` or `passes_chemistry` change.

## Answer
**It is a data problem, not a too-strict check.** None of the 185 failing spectra is a PVC spectrum. They fall into three groups, set by band evidence and not by the model:

| Group | n | Evidence | Verdict |
|---|---|---|---|
| Near-blank, water-vapour dominated | 99 | ≥3 sharp lines in 1760–1850 cm⁻¹ (H₂O bending lines, where polymers don't absorb), a comb of lines across 1300–1840 and 3400–3590, and a strong CO₂ doublet near 2360. The median raw absorbance range over 690–1300 is **0.006**, against 0.102 for passing spectra (about 17× less signal). | Not identifiable. They look "nylon-like" to a nearest-reference match only because the vapour comb fills the amide I/II region. |
| Styrenic with nitrile (ABS/SAN-like) | 75 | PS ring bands present in all (1601, 1492, 756, 698); C≡N near 2232 in 95%; ~960 and ~912 (polybutadiene) in ~90%. No 1427, 1330 or 1254. Median cosine 0.97 to Frond ABS. Within-group cosine 0.995, so probably **one item measured many times**. They match the nitrile-bearing Villegas "PS" spectra from #2 (cosine 0.98). | Clearly not PVC; ABS-like. Same material as the Villegas PS→ABS finding. |
| Polyolefin with carbonyl | 11 | 2915/2848/1465/720 and 1376, C=O at 1738 and 1712. No 1427 or 1254. 1239 in 5 of 11, no 1020. | Not PVC. Identity unclear: EVA or an oxidised polyolefin. |

All 315 passing spectra are nearest to the PVC reference (median cosine 0.55, against 0.28 for the failures). They show 1097 and 960 in 100% of cases and 1330 in 95%.

## Is the check too strict?
No. Dropping the "700 band is not the tallest" condition rescues **0** spectra: every failure also misses 1427 or 1254. The 700 condition fires on 76 spectra, the styrenic group, which is the condition doing its job.

**Caution in the other direction.** The check may be too *loose* on 1427 when a filler is present:
- **All 315 passing Villegas PVC show a sharp band at ~875 cm⁻¹, and their tallest band is a broad maximum at 1400–1420.** That is the pattern of calcium carbonate filler: a strong carbonate stretch near 1400–1430 that overlaps PVC's 1427 CH₂ bend, a sharp out-of-plane bend near 875–877, and a weak band near 712. 6 of 10 Kedzierski/Frond PVC references also show 875.
- The 1254 condition (CHCl bend) still holds for all of them, so these are filled PVC, not chalk.
- A check based on 1427 alone would be weak evidence. If the check is relaxed to 1427 + 1254 only, 32 of 1,183 non-PVC training spectra pass it, so the 700 condition is worth keeping.

## Other observations
- 100 of the 500 Villegas PVC rows are exact duplicates. `load()` already removes them.
- The water-vapour comb is also present in **138 of the 315 passing** spectra. Preprocessing removes only the CO₂ region (`KEEP`), not the H₂O lines.
- The C–Cl stretch (≈610–690) is mostly outside the grid (which starts at 680), so it cannot be checked here. The "690" column in the script measures only the edge of the grid.
- Impact on the model: **none today**. All 185 are already dropped by `passes_chemistry`, and `build/label_audit.csv` lists them.

## Decision for Michael
Should the 75 ABS-like Villegas "PVC" spectra be relabeled **ABS** in training, together with the 16 nitrile-bearing "PS" from #2? Yes or no. Caveat: they are probably one physical item, so they add a thin second ABS source. Recommendation: **no for now**. Keep them out until the authors confirm, or use at most a few as a library reference.

## Proposed follow-ups (queued)
1. Low-signal / water-vapour guard: say "not sure — spectrum is mostly water vapour/noise" when the raw sample signal is tiny. A user uploading a blank should never get a material name.
2. Dev experiment: suppress H₂O vapour lines (mask or smooth 1300–1900 and 3500–3600) and score LOLO at equal coverage.
3. Use this as dev evidence for the existing filler-flag task (CaCO₃ at ~875 and ~1420).

## Sources
Positions above come from these sources; full texts were not fetched, because the hosts are blocked in this session.
- ABS/SAN/HIPS marker bands (2237 C≡N, 966/911 polybutadiene): Mitchell et al., *Heritage Science* 1:28 (2013), https://doi.org/10.1186/2050-7445-1-28 (CC BY; cited earlier in #2).
- CaCO₃ in PVC (sharp ~876–877, strong ~1400–1410, weak ~714): Turkish J. Chem. 47(1) (2023), https://aj.tubitak.gov.tr/chem/issues/kim-23-47-1/kim-47-1-4-2205-70.pdf, and PMC10507025, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10507025/.
- Water vapour lines in 1400–1840 and 3440–3970 cm⁻¹: Ptashnik et al., *JQSRT* (2016), CC BY, https://discovery.ucl.ac.uk/10083002/.
- PVC bands checked (1427, 1330, 1254, 1097, 960): as in `core.BANDS`, unchanged.
