# Roadmap

Goal: the tool a materials lab trusts for unknown rubbers, plastics and foams.

## 1. Prove someone needs it
- [ ] Interview 10 people who identify polymers at work: "Show me the last unknown you couldn't identify."
- [ ] Get 3 of them to run a spectrum they are allowed to share
- [ ] Log every wrong or unhelpful answer as a GitHub issue
- **Done when:** 3 people use it twice without being reminded

## 2. Cover industrial materials
- [x] Audit every open rubber source for license and quality (docs/DATA_LICENSES.md): 9 usable spectra, so rubbers are screened, not classified
- [ ] Chemist review of rubber band assignments in `core.BANDS` (PENDING_REVIEW)
- [ ] Measure own reference set (about 10 items per rubber, 2–3 suppliers) on an instrument you're allowed to use
- [ ] Add EPDM, nitrile, neoprene, silicone, fluoroelastomer (FKM), natural rubber, SBR and polyurethane foam
- [ ] At least 20 spectra per material from 2 or more sources
- [ ] Hold out one full source as a new, unseen test
- **Done when:** 95% right when it answers, and it answers at least 70%, on the new test

## 3. Handle real samples
- [x] Read Thermo .spa files (checked against 380 FLOPP exports)
- [ ] Read Bruker OPUS files
- [x] Batch upload with a CSV or PDF report
- [ ] Reject at least 80% of materials it was never taught
- [ ] Flag likely fillers and two-material blends

## 4. Get it seen
- [x] Put a live demo online (Streamlit Community Cloud, redeploys on every merge to main)
- [ ] Send license/permission emails to the dataset authors (Kedzierski, Jung, De Frond/Rochman)
- [ ] Verify the mislabeled-polystyrene finding by eye, contact the authors, then publish it
- [ ] Post a 60-second demo video
