# Nightly queue

Overnight agents take the first unchecked task (see `NIGHTLY_AGENT.md`). Michael reorders this list in the morning.
Tasks marked **[needs Michael]** are skipped by agents.

## Model (from experiments/RESULTS.md, 2026-12-21)
- [x] **Ship the E6 winner.** Change `identify()` to answer only when the top1–top2 *margin* clears a cutoff and, for classes with a band list, at least 70% of expected bands are found. Keep showing library match (rule 4). Choose the margin cutoff in `train.py` on dev data with the existing objective, never on tests. Re-score sealed tests, and label them in README/model card as "re-scored, tests already seen — not a new claim".
- [ ] **Investigate Villegas PS → ABS (16 dev spectra).** Plot them against PS and ABS references, check ABS's nitrile band at 2237 and butadiene at 966. Write findings to `docs/findings/villegas_ps_abs.md`. Is it a label problem or a model problem? → decision for Michael.
- [ ] **Investigate FLOPP PE → "PE/PP blend" (13 dev spectra).** Is the PP CH₃ band at 1376 present? Should the blend class need stronger evidence? Findings doc plus a recommendation.
- [ ] **Shift augmentation.** Add ±4 cm⁻¹ shift copies to training if the dev selective metrics (E6 table) don't get worse. Report LOLO per lab.
- [ ] **Add a 4th lab: microplastiX SpecDB** (Zenodo 10149551, CC BY 4.0). Add a license entry first, map labels, and use it as a new held-out lab for a fresh, unseen test. This is the path to a new accuracy claim.

## Findings to verify
- [ ] **Silicone hiding in Kedzierski "Other material".** Found by Michael while testing FLOPP-e SR_1: training spectra `M23_080614_315_TM0023E12` (match 0.936) and `M4_030614_315_TM0011C8` (0.873) look like silicone; 6 more "Other material" spectra show ≥4 of 5 silicone bands (M14_060614_315_TM0008E11, M14_060614_500_TM0004E8, M14_060614_500_TM0004E9, M204_300914_2_TM0032A2, M204_300914_500_TM0032F12, M204_300914_500_TM0033A6). Plot each against the Primpke 2018 silicone references and mark 1258 (Si–CH₃), 1080/1010 (Si–O–Si) and 790 (Si–C). Write `docs/findings/kedzierski_silicone.md` with the plots described and a per-spectrum verdict (clearly silicone / unclear / not silicone). **Decision for Michael:** relabel the clear ones as "Silicone rubber" in training (record in MODEL_CARD per rule 3), which would give silicone a second training lab? Training data only; do not change any test label.

## Subtypes and minority materials (added 2026-12-21)
Design rule: identify the **family** first (Nylon, PE, PP, Polyester, PU, PVC…), then report a **subtype** only when it clears its own cutoff, chosen on dev data. Otherwise show "type uncertain" and the standard confirmatory test (e.g. DSC melting point for nylons). Never let subtype errors lower family accuracy.
- [ ] **Subtype labels in data.py.** Keep `label` (family) and add `subtype` from source labels: Jung and Villegas already have HDPE/LDPE (currently merged into PE). Map Open Specy identities later. No model change yet; add per-subtype counts to the model card.
- [ ] **HDPE vs LDPE experiment (dev only).** A second-stage classifier inside PE, scored leave-one-lab-out (Villegas vs Kedzierski/Frond where labeled). Report subtype accuracy at equal coverage and which bands drive it (expect the CH₃ ~1378 and 720/730 doublet). Ship only if it beats "always uncertain" without hurting the family result.
- [ ] **Subtype band literature sweep.** Open-access sources for: PA6 vs PA6,6 vs PA11/12 vs aramid; HDPE vs LDPE vs LLDPE; PP homopolymer vs random/impact copolymer; PU ester vs ether; PET vs PBT vs PETG; rigid vs plasticized PVC (phthalate bands). Output `docs/findings/subtype_bands.md` with positions, assignments, citations, and a rating per pair: *clear by IR / subtle / needs another method*. Do not edit BANDS; Michael reviews.
- [ ] **Pool minority materials from Open Specy.** For nylon (by subtype: PA6 143, PA6,6 47, PA11/12 17, aramid 17), PVC (264), PU (144), PLA (503), EVA (122) and PC (57): list the source labs, check and record each lab's license in DATA_LICENSES.md ("Candidates"), drop synthetic or partial-range spectra, and propose a leave-one-lab-out split. Don't train yet; output the plan with counts and licenses for Michael.
- [ ] **Villegas PVC audit (185 training spectra fail the PVC chemistry check).** Plot a sample against good PVC references; check 1427, 1254, 1330, 960 and 690–610 (C–Cl). Is it mislabeled data or a too-strict check in `passes_chemistry`? Findings doc and a decision question for Michael.

## Public expertise (literature and open data)
- [ ] **Band literature sweep: rubbers.** For each `PENDING_REVIEW` rubber in `core.BANDS`, find 2+ open-access sources (papers, instrument application notes, standard abstracts) giving band positions. Write `docs/findings/rubber_bands_literature.md` with a table: band, assignment, positions per source, citations, and agree/disagree. Propose FKM, butyl, NR and ACM band lists the same way. Do not edit `BANDS`; Michael decides.
- [ ] **Band literature sweep: diagnostic vs. supporting.** For the plastics in `BANDS`, cite which bands are *diagnostic* (rule a material in or out) per the literature. Output a findings doc with a proposed `DIAGNOSTIC` set; then run an E1-style dev experiment where the band veto counts only diagnostic bands.
- [ ] **Open data scout.** Search Zenodo, Figshare, Dryad, Mendeley Data, PANGAEA and OSF for FTIR polymer or rubber datasets released since 2026-12-21 under CC BY / CC0. Add candidates to `DATA_LICENSES.md` ("Candidates") with license evidence. Repeat monthly (append a new dated task when done).
- [ ] **Weathering literature.** Summarize open-access work on the carbonyl index and oxidation bands in PE and PP; propose how Bandwise should treat weathered spectra (warning, separate check, or augmentation). Dev experiment if feasible.
- [ ] **ATR vs. transmission correction.** From open-access sources, describe the standard ATR correction (penetration-depth scaling) and test on dev whether applying it to transmission-mode training data improves leave-one-lab-out results.

## Features
- [ ] **Chart: overlapping band labels.** When two expected bands are within ~20 cm⁻¹ (e.g. PU 1725 and found-at 1708), their labels print on top of each other. Stagger or merge them. Reported by Michael from the PU 2 foam spectrum, 2026-12-21.
- [ ] **PU amide II (1530) often marked missing.** On dev PU spectra only, check where amide II actually appears (e.g. 1510–1545) and whether the ±12 cm⁻¹ tolerance is too tight for broad bands. Propose a per-band tolerance with a citation; Michael reviews.
- [ ] Bruker OPUS reader. Find openly licensed sample files first; check the license of any parsing library.
- [ ] Filler and blend flags: calcium carbonate (~1420 and 875 cm⁻¹), talc, silica. Evaluate on dev; mark bands PENDING_REVIEW.
- [ ] FKM / fluoroelastomer band screen (strong C–F 1100–1250 cm⁻¹); no spectra needed. PENDING_REVIEW.
- [ ] App: show "why not sure" with the specific missing bands when the band veto triggers.
- [ ] Draft `docs/CASE_STUDY.md`: a 600-word portfolio write-up (problem, honest metrics, the two data findings, what's next).

## Follow-ups (nightly 2026-12-22)
- [ ] **Library-match floor on top of the margin rule (dev only).** "Other material" has no band list, so the band check can't veto it, and the margin rule ignores library match. Dev LOLO: margin ≥ 0.42 + bands gives 84.8% answered, 11 wrong, 10.0% unknowns named; adding match ≥ 0.82 gives 81.4%, 7 wrong, 4.5%. Choose the floor jointly with the margin in `train.py` on dev with the existing objective. Caution: this idea was prompted partly by a miss seen in the already-seen Jung re-score; decide on dev numbers only.
- [ ] **Equal-coverage comparison now ties.** With the margin rule SpectraIQ makes 6 mistakes at 795 answers vs 6 (library, margin cutoff) to 9 (library, match cutoff). Add the LOLO dev version of this comparison to `experiments/run.py` so future rule changes report it on dev before touching tests.
- [ ] **[needs Michael] Rubber screen could not be rebuilt in the nightly sandbox.** The reference download host (was Open Specy on cloudfront; since main's switch, the Primpke 2018 supplement on static-content.springer.com) is blocked by the environment's network policy, so `build/` has no rubber screen and `test_rubber_screen` is skipped. `results.json` keeps the last rubber report marked `rebuilt_this_run: false`. Allow static-content.springer.com in the nightly environment's network settings.

## [needs Michael]
- [ ] Confirm rubber band assignments in `core.py` (`PENDING_REVIEW`).
- [ ] Decide "Acrylic" naming: rename to "Acrylic fiber (PAN)"? PMMA fiber was called Acrylic.
- [ ] [needs Michael] Send the permission emails (drafts in the private notes repo).
- [x] New README screenshot.
- [x] Deploy (Streamlit Community Cloud).
