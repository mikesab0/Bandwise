# SpectraIQ

**Identifies polymers from FTIR spectra, shows the peaks behind each answer, and says "not sure" when the evidence is weak.**

![SpectraIQ identifying EVA](docs/screenshot.png)

A wrong material ID can derail a failure analysis. A plain library search still returns a top hit for a material it has never seen. SpectraIQ is built to hold back instead.

## Results

Tested on spectra kept out of training, including a lab the model never saw.

| Test | Spectra | Answered | Right when it answered |
|---|---|---|---|
| Different lab (Jung 2018) | 757 | 86.9% | **99.5%** |
| Weathered particles (FLOPP-e) | 191 | 71.7% | **97.8%** |

*Re-scored on 2026-12-22 after switching to the margin + band rule (see How it works). These tests had already been seen, so this is **not a new accuracy claim**. The first scoring, with the earlier model-score + library-match rule, was 88.6% / 99.9% (different lab) and 71.7% / 97.8% (weathered).*

**Against plain library matching**

| | SpectraIQ | Library match |
|---|---|---|
| Mistakes when both answer the same number (795) | 6 | 6 to 9, depending on its cutoff |
| Accuracy when forced to answer everything, different lab | 98.3% | **98.9%** |
| Accuracy when forced to answer everything, weathered | 92.7% | **95.3%** |

SpectraIQ is not better at guessing, and with the current rule it is no better than library matching with a margin cutoff at the same coverage (6 vs 6 mistakes). Where it does better is materials it was never taught: it now stays silent on 47% of them (was 36%). The differences are a handful of spectra, so treat them as promising, not proven.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The first run downloads open spectra (about 54 MB, plus a 240 MB library it trims to 50 rubber spectra and deletes) and trains the model in a few minutes. On a Mac you can instead run `bash start.sh`.

Upload Thermo OMNIC `.spa`, a CSV/TXT with wavenumber and intensity columns, or uncompressed JCAMP-DX. Drop in many files at once for a batch table, and download results as CSV or a PDF report.

**Deploy:** the included `Dockerfile` runs on Hugging Face Spaces (Docker SDK) or any container host. It trains while the image builds, so visitors never wait.

## A data problem found along the way

In the Villegas-Camacho 2024 (C4) dataset, a model trained only on other labs calls **151 of 500 spectra labeled polystyrene polypropylene**. The ones plotted show PP's CH3 band near 1376 cm⁻¹ and lack the polystyrene ring bands near 700 and 756. Flagged training spectra are written to `build/label_audit.csv`. This has not yet been confirmed with the authors.

## Rubbers: screened, not identified

Labs care most about rubbers, but open rubber FTIR data is scarce. After license and quality checks, only 9 usable spectra exist across 6 rubbers (NBR, silicone, EPDM, SBR, neoprene, SIS), and none for FKM, butyl or PU foam. That is too few to train or test honestly, so SpectraIQ runs a **rubber reference screen**: if the main model has no confident answer, it compares the spectrum with those references and checks cited bands, and shows the result as an *unvalidated suggestion*. On the one rubber spectrum available from another lab (FLOPP-e silicone), it suggests silicone with all 5 bands found.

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

De Frond 2021 (FLOPP, FLOPP-e), Kedzierski 2019, Jung 2018 and Villegas-Camacho 2024, fetched through the [`xpectrass`](https://pypi.org/project/xpectrass/) package; rubber references from Primpke 2018 via the [Open Specy](https://www.openspecy.org) library. Spectra and trained models are not redistributed here.

**Licenses:** FLOPP/FLOPP-e are CC BY-NC and Kedzierski/Jung state no license, so this build is free and non-commercial. Source-by-source details, attribution and the path to a commercial version: [docs/DATA_LICENSES.md](docs/DATA_LICENSES.md).

Built by Michael Sabatino with Claude Code. Code is MIT licensed.
