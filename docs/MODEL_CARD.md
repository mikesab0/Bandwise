# Model card

**Intended use:** a first-pass identification of common polymers from ATR-FTIR spectra, reviewed by a person.
**Not for:** safety, regulatory or legal decisions, quantifying blends, or identifying additives and fillers.

## Training data
1,429 spectra, 17 classes: ABS, acrylic, cellulose, cellulose acetate, EVA, nylon, PE, PE/PP blend, PET, PLA, PP, PS, PVC, polycarbonate, polyurethane, filled rubber and "other material".

## Known failures
- **Mostly PE and PP.** They are 862 of the 948 named test spectra.
- **No test coverage:** PLA, acrylic, filled rubber and PE/PP blend have no named test spectra. ABS and polycarbonate have one each.
- **Unfamiliar materials:** it stayed silent on 22 of 47 spectra outside the test labels (17 with the earlier rule). 39 of those are Jung's "Mixture" group; it called 30 of them PE/PP blend and answered confidently on 22.
- **Weathered PE:** it answered only 14 of 49.
- **HDPE and LDPE** are not separated.
- **No library-match floor.** The margin rule does not use the library match. On a re-score of the (already seen) Jung test, one PE spectrum was confidently called "Other material" with margin 0.85 but library match only 0.24. "Other material" has no band list, so the band check cannot catch it. A dev-only follow-up is queued.

- **Acrylic is acrylic fiber (PAN).** The class comes from fibers with a nitrile band. A PMMA fiber from FLOPP-e (not a test label) was called "Acrylic" with high confidence, so treat "Acrylic" as polyacrylonitrile-type fiber, not PMMA.

## Rubber screen (not part of the model above)
- **What:** cosine match against 9 Primpke 2018 ATR rubber spectra (NBR 2, silicone 2, EPDM 2, SBR 1, neoprene 1, SIS 1) on the model's derivative features.
- **Cutoff:** 0.924, set so that 1% of the non-rubber dev library would be flagged. No rubber spectra were used to set it. References come from the original 2 cm⁻¹ supplementary data (earlier builds used Open Specy's 6 cm⁻¹ copies, cutoff 0.921).
- **Shown only** when the main model is not sure, or answers "Rubber (filled)" or "Other material". Always labeled an unvalidated suggestion.
- **Checks:** one silicone spectrum from another lab (FLOPP-e SR_1): closest reference is silicone, all 5 bands found, match 0.921, just **below** the cutoff, so no suggestion is shown. n = 1; the cutoff was not adjusted to pass it.
- **Suspected cause:** the non-rubber dev library used to set the cutoff appears to contain silicone filed as Kedzierski "Other material" (match 0.936 to FLOPP-e SR_1). If those are confirmed as silicone and relabeled, the cutoff should be recomputed.
- **Band assignments** for rubbers are cited (Socrates 2001; Launer & Arkles 2013) and pending review by a chemist.
- **Excluded:** Cowger et al. plate-reader rubber spectra, which failed visual inspection (see DATA_LICENSES.md).

## Label decisions
- Five FLOPP-e spectra filed as PVC are named EVA and show EVA bands, so they are treated as EVA. They are in the test set.
- Kedzierski "R" shows both PE and PP bands, so it is "PE/PP blend" and kept apart from FLOPP rubber.
- Kedzierski's unresolved groups are "other material". So is its cellulose group, whose single broad band is not convincing cellulose.
- Kedzierski and Villegas-Camacho training spectra must show their polymer's key bands. Test spectra are never filtered this way.

## Licenses
FLOPP and FLOPP-e are CC BY-NC 4.0; Kedzierski 2019 and Jung 2018 state no license; Villegas-Camacho 2024 and Primpke 2018 are CC BY 4.0. The model is for non-commercial use. See DATA_LICENSES.md.

## Decision rule
Since 2026-12-22: answer only when the top1–top2 model-score margin is at least the cutoff (0.42, chosen in `train.py` on leave-one-lab-out dev predictions with the existing objective: right answers − 3 × wrong answers − 0.5 × unknowns named) **and**, for classes with a band list, at least 70% of the expected bands are found (`core.MIN_BANDS`, from experiments E1/E6). On dev this answered 84.8% with 11 wrong answers, versus 85.0% and 24 wrong for the earlier rule (model score ≥ 0.62 and library match ≥ 0.82); unknowns named were 10% under both.

## Test discipline
The model and cutoffs were fixed on training data before the tests were scored. On 2026-12-22 the tests were **re-scored** under the margin rule; that re-score is not a new claim, because the tests had already been seen. The same-coverage comparison was added afterward. **These tests have now been seen**, so future improvements need new test data to support new claims.
