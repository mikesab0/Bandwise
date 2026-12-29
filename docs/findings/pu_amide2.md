# PU amide II (1530) "often marked missing": dev check

Date: 2026-12-29. Script: `experiments/pu_amide2.py`, which uses dev data only. Sealed tests are not loaded.
There are 14 dev Polyurethane spectra: 13 from Frond (FLOPP) and 1 from Kedzierski. That is a small sample, so read the shares as rough.

## Answer: amide II is not the problem on dev
- At the current ±12 cm⁻¹ tolerance, amide II is found in **13 of 14** dev PU spectra. The peaks sit at 1528–1536, the 2nd-derivative centres at 1532–1544, and the FWHM is about 20–44 cm⁻¹.
- The one miss, Kedzierski `M7_050614_500_TM0026D1`, has **no band at all** between 1480 and 1580. It also shows only 1 of 6 PU bands, so a wider tolerance would not rescue it and should not.
- Widening amide II does not help any PU spectrum, but it raises how often non-PU dev spectra "find" a PU amide II band, from 26.6% (±12) to 31.8% (±25). Nylon's own amide II at about 1540 already hits 94–100%.
- MDI-based PU also has an aromatic ring band near 1510 (FLOPP_PU_21 shows peaks at 1508 and 1536). A window that reaches 1510 would count the ring band as amide II.
- **Recommendation: keep 1530 at ±12.**

## The band that is really missed: N–H stretch (3325)
Share of dev PU spectra where each expected band is found at ±12:

| band | 3325 N–H | 1725 C=O | 1700 H-bonded C=O | 1530 amide II | 1222 | 1078 C–O–C |
|---|---|---|---|---|---|---|
| found | 0.36 | 0.79 | 0.50 | 0.93 | 0.93 | 0.64 |

The N–H maxima fall at 3292–3336 (median about 3310), which is often more than 12 cm⁻¹ from 3325. Tolerance sweep on dev:

| N–H centre ± tol | PU found | non-PU dev spectra that also "find" it | worst classes |
|---|---|---|---|
| 3325 ± 12 (now) | 5/14 | 8.8% | Acrylic 0.67 |
| 3325 ± 20 | 9/14 | 17.2% | Cellulose 1.00, Acrylic 0.83 |
| 3315 ± 25 | 13/14 | 21.8% | Cellulose 1.00, Acrylic 1.00, ABS 0.71 |
| 3310 ± 30 | 13/14 | 25.7% | + Nylon 0.82 |

The cost is O–H: cellulose and other hydroxyl-bearing spectra have broad bands in the same region.

**Proposal (Michael reviews; `BANDS` not edited):** move PU N–H to 3315 with a per-band tolerance of ±25. That band would then help to *confirm* PU, but it is weak evidence for ruling other materials *out*, because O–H also lands there. This fits the "diagnostic vs. supporting" queue task.

The 1725/1700 pair is a separate issue. Most spectra show one carbonyl, either near 1728 or near 1704, rarely both, so each band alone is missed about 20–50% of the time. Counting "either carbonyl" as one band would fit the chemistry better than a wider tolerance.

## Chemistry and citations
Unverified: these come from search-result abstracts and table snippets. PMC, arXiv and spectroscopyonline.com were blocked in this session, so I could not read the full texts.
- Free N–H is near 3440 cm⁻¹. Hydrogen-bonded urethane N–H is near 3320–3340 cm⁻¹, and urethane N–H stretch is reported at 3319. Sources: *Materials* 2019, 12, 887 (PMC6471510, Table 3); *Polymers* 2017, 9, 277 (PMC6432084, Table 1).
- Amide II, δ(N–H) + ν(C–N), is reported at about 1527–1545 cm⁻¹ in the same sources and in arXiv:1307.2671.

Bulk PU is mostly H-bonded, so the dev N–H position (median about 3310) agrees with these sources.

## Not done
- The PU 2 foam spectrum from the original report is `FLOPP-e_PU_2`, which is in the **sealed test set**, so it was deliberately not examined.
- No model, label, `BANDS` or `explain()` change. Dev model numbers are unchanged.
