# SpectraIQ: instructions for Claude Code

Polymer identification from FTIR. Priorities, in order: correct chemistry, honest accuracy, knowing when to say "not sure", then features.

## Commands
- Build model and score tests: `python -m spectraiq.train`
- Compare models, training data only: `python -m spectraiq.select_model`
- Tests (build first): `python -m pytest -q`
- App: `streamlit run app.py`

## Layout
- `spectraiq/core.py`: reading files, preprocessing, `identify()`, band table `BANDS`
- `spectraiq/data.py`: dataset download, label fixes, train/test split
- `spectraiq/train.py`: training, cutoffs, sealed tests; writes `build/` and `docs/results*`
- `spectraiq/rubber.py`: unvalidated rubber reference screen; selection list in `spectraiq/rubber_refs.csv` (IDs only)
- `spectraiq/report.py`: PDF report
- `docs/DATA_LICENSES.md`: license of every source. Update it before adding any data.
- `app.py`: Streamlit interface

## Rules
1. Never tune on the test sets (`split == "test"`). They have already been seen, so a new accuracy claim needs a new held-out source.
2. Split by lab or source, never by random spectrum. Near-duplicates make random splits look better than they are.
3. Never filter or relabel test spectra to raise a score. Record any label change in `docs/MODEL_CARD.md` with its spectral evidence.
4. Always report library matching next to the model, including when it wins.
5. Never add employer, customer or other private spectra, even for testing.
6. Do not commit `build/`, `.cache/` or third-party spectra. Check a dataset's license before adding it.
7. New band assignments need a cited reference. Ask Michael to confirm the chemistry.
8. Run training and tests before saying something works. Update README and model card numbers when results change.

## Next up
See `ROADMAP.md`. Start with the first unchecked item unless told otherwise.
