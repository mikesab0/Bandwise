# Learning path: the chemistry behind SpectraIQ

You have a chemistry degree; this fills the gaps between "I know IR" and "I can defend every answer this model gives".
Each unit ends with an **output that improves SpectraIQ**, so learning and building are the same 30 minutes.
Order matters: units 1–3 unlock the PENDING_REVIEW work; 4–6 make the model better than a library search.

Free resources are marked 🆓. Books are worth borrowing (Geneseo alumni library access, interlibrary loan) before buying.

---

## Unit 1. Reading polymer IR spectra fast (week 1–2)
**Learn:** group frequencies for C–H, C=O, C–O, N–H, C≡N, aromatic rings; why CH₂ rocking at 720 splits in crystalline PE; how to tell PE from PP from a 1376 band; ester vs. amide vs. urethane carbonyls.
- 🆓 Brian C. Smith, *Spectroscopy* magazine column **"The Infrared Spectra of Polymers"** (multi-part series, free online). The single best match for this project.
- Brian C. Smith, *Infrared Spectral Interpretation: A Systematic Approach* (CRC). Short, practical.
- Socrates, *Infrared and Raman Characteristic Group Frequencies* (Wiley). The reference already cited in `core.py`.
- 🆓 SDBS (AIST) and the NIST Chemistry WebBook for small-molecule practice spectra.

**Practice:** open each sample in the app, cover the answer, and name the polymer from the bands alone.
**Output:** review every non-rubber band list in `core.BANDS`. Mark each band **diagnostic** (rules a material in or out) or **supporting**. That distinction makes the band veto smarter. Open a PR or leave comments.

## Unit 1b. Subtypes within a family (week 2)
**Learn:** what IR can and can't separate inside one family, and which other method settles it.
- Nylons: PA6 vs PA6,6 vs PA11/12 vs aramid. Amide I/II are shared; differences are small fingerprint and crystal-form bands. DSC melting point (about 220 °C vs about 260 °C) is the usual confirmation.
- PE: HDPE vs LDPE vs LLDPE (branching → CH₃ ~1378; crystallinity → 720/730 doublet).
- PP: homopolymer vs random or impact copolymer (ethylene sequences).
- PU: ester vs ether soft segments. PVC: rigid vs plasticized (phthalate esters).
- Polyesters: PET vs PBT vs PETG vs PLA.

**Practice:** buy cheap, clearly labeled **3D-printing filaments** (PLA, PETG, ABS, ASA, PA6, PA12, PC, TPU from 2–3 brands). They're one of the easiest sources of known-subtype samples to measure.
**Output:** review `docs/findings/subtype_bands.md` when the nightly agent writes it, and mark each pair *clear by IR / subtle / needs another method*. That rating decides what SpectraIQ is allowed to claim.

## Unit 2. How ATR changes a spectrum (week 2)
**Learn:** penetration depth vs. wavenumber (why low-wavenumber bands look stronger in ATR than in transmission); contact pressure; diamond vs. germanium crystals; anomalous dispersion shifting strong bands; why carbon-black-filled rubber gives weak, sloping spectra.
- 🆓 PIKE Technologies, **"ATR – Theory and Applications"** application note (free PDF).
- 🆓 Thermo Fisher and Bruker ATR technical notes (free).

**Output:** this explains why the Cowger plate-reader rubbers failed and why augmentation's "ATR effect" was simulated. Write a 5-line note in `docs/MODEL_CARD.md` on which sample types SpectraIQ should warn about (thick black rubber, poor contact, very thin films).

## Unit 3. Rubbers and elastomers (week 3–4) — your moat
**Learn:** what each base polymer looks like (NBR, EPDM, silicone, FKM, CR, NR/IR, SBR, butyl, ACM/AEM, PU); how vulcanization, carbon black, plasticizers and fillers hide them; why labs use **pyrolysis-IR** for black rubber.
- **ASTM D3677**, *Standard Test Methods for Rubber Identification by Infrared Spectrophotometry*, and **ISO 4650**, *Rubber — Identification — Infrared spectrometric methods*. Paid standards; ask a library, or read the scope and abstracts free. They describe how industry identifies rubber, which is exactly what SpectraIQ should mimic.
- Martin Forrest, *Rubber Analysis: Polymers, Compounds and Products* (De Gruyter / Smithers).
- 🆓 Agilent application note **"Rapid identification of O-rings, seals and gaskets"** (5990-9878EN), with real band tables for seal materials.

**Output:** confirm or correct the six rubber band lists marked `PENDING_REVIEW` in `core.py`, and add FKM bands with a citation. This is the review the nightly agents cannot do for you.

## Unit 4. Fillers, additives and weathering (week 5)
**Learn:** calcium carbonate (~1420, 875), talc (~1015, 670), silica (~1080), TiO₂ (broad below 700), kaolin; plasticizers (phthalate ester ~1725, 1280, 1120); oxidation and the **carbonyl index** in weathered PE/PP.
- 🆓 Almond et al. (2020) "Determination of the carbonyl index of polyethylene and polypropylene using specified area under band methodology with ATR-FTIR", *e-Polymers* (open access).
- Hummel & Scholl, *Atlas of Polymer and Plastics Analysis* (additives volumes). Library.

**Output:** the band list for a filler-and-plasticizer flag (queue task), plus a rule for "weathered PE" so the hardest sample stops being "not sure" for the wrong reason.

## Unit 5. Chemometrics: how the model sees a spectrum (week 6–7)
**Learn:** baseline correction, derivatives (Savitzky–Golay), SNV and normalization; PCA; PLS-DA vs. logistic regression; why **leave-one-lab-out** validation beats random splits; calibration and rejecting unknowns.
- 🆓 Cowger et al. (2020) "Critical Review of Processing and Classification Techniques for Images and Spectra in Microplastic Research", *Applied Spectroscopy* 74(9):989.
- 🆓 scikit-learn user guide: *Cross-validation* and *Probability calibration* chapters.
- Varmuza & Filzmoser, *Introduction to Multivariate Statistical Analysis in Chemometrics* (CRC).

**Practice:** run `python experiments/run.py` and explain each table in `experiments/RESULTS.md` out loud.
**Output:** suggest one experiment of your own and add it to `NIGHTLY_QUEUE.md`. You will understand *why* the band veto works, which is the story that gets you hired.

## Unit 6. Data judgment (ongoing)
**Learn:** how to spot a mislabeled spectrum (you already found two); licenses (CC BY vs. BY-NC); what makes a good reference set (many items, several suppliers, both labs and instruments).
- 🆓 Open Specy web app (openspecy.org): upload spectra and see how a library search ranks them.
- 🆓 De Frond et al. 2021 (FLOPP) and Primpke et al. 2018 papers: how real libraries were built.

**Output:** a measurement plan, `docs/REFERENCE_SET_PLAN.md`: which rubbers, which suppliers, how many items, which instrument. That turns your chemistry into commercially owned data.

---

## How you learn from the nightly agent
Every nightly PR ends with a **"Learn" section**: the chemistry or statistics behind that night's change in under 150 words, one open-access source, and one question for you. Answer the question in your PR comment, and the next agent checks your answer and builds on it. Your 8-minute review becomes a daily lesson tied to real data.

## Weekly check-in (Sunday, optional, 15 min)
Ask Claude: *"Quiz me on this week's PR Learn sections and the unit I'm on."* Keep a running list of what you got wrong in `docs/learning_log.md`; gaps become units.
