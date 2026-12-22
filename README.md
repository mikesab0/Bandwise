# Bandwise

**Identifies polymers from FTIR spectra, shows the peaks behind each answer, and says "not sure" when the evidence is weak.**

**[Try the live demo →](https://bandwise.streamlit.app)** &nbsp; [![tests](https://github.com/mikesab0/Bandwise/actions/workflows/test.yml/badge.svg)](https://github.com/mikesab0/Bandwise/actions/workflows/test.yml)

![Bandwise identifying a PET fragment from another lab: verdict, checks, and the bands behind the answer](docs/screenshot.png)

No spectrum handy? Pick a sample in the app, or download a Thermo `.spa` file from the [FLOPP-e library](https://acs.figshare.com/articles/dataset/_ATR-FTIR_Spectral_Libraries_of_Plastic_Particles_FLOPP_and_FLOPP-e_for_the_Analysis_of_Microplastics/17070065/1) and drop it in.

A wrong material ID can derail a failure analysis. A plain library search still returns a top hit for a material it has never seen. Bandwise is built to hold back instead.

## Results

Tested on spectra kept out of training, including a lab the model never saw.

| Test | Spectra | Answered | Right when it answered |
|---|---|---|---|
| Different lab (Jung 2018) | 757 | 86.9% | **99.5%** |
| Weathered particles (FLOPP-e) | 191 | 71.7% | **97.8%** |

*Re-scored on 2026-12-22 after switching to the margin + band rule (see How it works). These tests had already been seen, so this is **not a new accuracy claim**. The first scoring, with the earlier model-score + library-match rule, was 88.6% / 99.9% (different lab) and 71.7% / 97.8% (weathered).*

**Against plain library matching**

| | Bandwise | Library match |
|---|---|---|
| Mistakes when both answer the same number (795) | 6 | 6 to 9, depending on its cutoff |
| Accuracy when forced to answer everything, different lab | 98.3% | **98.9%** |
| Accuracy when forced to answer everything, weathered | 92.7% | **95.3%** |

Bandwise is not better at guessing, and with the current rule it is no better than library matching with a margin cutoff at the same coverage (6 vs 6 mistakes). Where it does better is materials it was never taught: it now stays silent on 47% of them (was 36%). The differences are a handful of spectra, so treat them as promising, not proven.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The first run downloads open spectra (about 63 MB, including 9 rubber references from the original publication) and trains the model in under a minute. On a Mac you can instead run `bash start.sh`.

Upload Thermo OMNIC `.spa`, a CSV/TXT with wavenumber and intensity columns, or uncompressed JCAMP-DX. Drop in many files at once for a batch table, and download results as CSV or a PDF report.

**Deploy:** the live demo runs on Streamlit Community Cloud and redeploys on every merge to `main`, after the test workflow passes on the pull request. The `Dockerfile` runs on any container host and trains while the image builds.

## A data problem found along the way

In the Villegas-Camacho 2024 (C4) dataset, a model trained only on other labs calls **151 of 500 spectra labeled polystyrene polypropylene**. The ones plotted show PP's CH3 band near 1376 cm⁻¹ and lack the polystyrene ring bands near 700 and 756. Flagged training spectra are written to `build/label_audit.csv`. This has not yet been confirmed with the authors.

## Rubbers: screened, not identified

Labs care most about rubbers, but open rubber FTIR data is scarce. After license and quality checks, only 9 usable spectra exist across 6 rubbers (NBR, silicone, EPDM, SBR, neoprene, SIS), and none for FKM, butyl or PU foam. That is too few to train or test honestly, so Bandwise runs a **rubber reference screen**: if the main model has no confident answer, it compares the spectrum with those references and checks cited bands, and shows the result as an *unvalidated suggestion*. On the one rubber spectrum available from another lab (FLOPP-e silicone), the closest reference is silicone with all 5 bands found, but its match (0.921) sits just below the cutoff (0.924), so the screen stays silent. The cutoff is not adjusted to rescue it; see the model card.

A second data problem turned up: in the Cowger et al. plate-reader library, spectra labeled silicone rubber have none of silicone's Si–CH₃ (1258 cm⁻¹) or Si–O–Si (1010–1090 cm⁻¹) bands, and most nitrile and natural rubber spectra are featureless. They were excluded. See [docs/DATA_LICENSES.md](docs/DATA_LICENSES.md).

## How it works

1. Converts to absorbance on a common grid and drops the CO2 and diamond-ATR noise regions.
2. Takes a first derivative and scales it, which removes baseline and thickness effects.
3. Classifies with logistic regression, chosen over SVM, LDA, extra trees and library matching using training data only.
4. Answers only if the model's top material beats the runner-up by a margin set on training data, and at least 70% of that material's expected bands are present. The library match is always shown beside it.
5. If there is no confident answer, screens against rubber references and shows any close match as an unvalidated suggestion.
6. Shows which expected bands were found. Bands don't pick the material, but too many missing bands veto an answer.

Details and known failures: [docs/MODEL_CARD.md](docs/MODEL_CARD.md). What's next: [ROADMAP.md](ROADMAP.md).

## Data and credit

De Frond 2021 (FLOPP, FLOPP-e), Kedzierski 2019, Jung 2018 and Villegas-Camacho 2024, fetched through the [`xpectrass`](https://pypi.org/project/xpectrass/) package; rubber references from the Primpke 2018 supplement (Springer, CC BY 4.0). Spectra and trained models are not redistributed here.

**Licenses:** FLOPP/FLOPP-e are CC BY-NC and Kedzierski/Jung state no license, so this build is free and non-commercial. Source-by-source details, attribution and the path to a commercial version: [docs/DATA_LICENSES.md](docs/DATA_LICENSES.md).

Built by Michael Sabatino with Claude Code. Code is MIT licensed.
