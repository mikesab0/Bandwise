# Data and licenses

Checked 2026-12-21. This is a good-faith summary, not legal advice. Re-check before any commercial use.

## Bottom line

- **SpectraIQ as built is free and non-commercial.** Two training/test sources are CC BY-NC and two state no license, so the model cannot be sold or used in a paid product as-is.
- A free public demo, a portfolio, research and teaching are fine, with attribution (below).
- A commercial version needs either written permission from the NC/unstated sources, or replacement data (spectra you measure yourself on samples you own, plus the CC BY sources).
- No third-party spectra are committed to this repository. They are downloaded at build time from the publishers. `spectraiq/rubber_refs.csv` holds only IDs and labels.

## Sources

| Source | Used for | Spectra | License | Commercial use | Evidence |
|---|---|---|---|---|---|
| Villegas-Camacho et al. 2024, *FTIR-Plastics* (C4) | Training | 3,000 (≤60 per type kept) | CC BY 4.0 | ✅ with attribution | Zenodo record [10736650](https://zenodo.org/records/10736650) lists CC BY 4.0. Note: the *Data in Brief* article itself is CC BY-NC; the dataset record is CC BY. |
| Kedzierski et al. 2019, *Chemosphere* 234:242 | Training | 970 | Not stated | ❓ treat as no | Spectra were distributed with the paper; no data license found. Ask the authors. |
| De Frond et al. 2021, FLOPP | Training | 186 | CC BY-NC 4.0 | ❌ | ACS Figshare supplement [17070065](https://acs.figshare.com/articles/dataset/_ATR-FTIR_Spectral_Libraries_of_Plastic_Particles_FLOPP_and_FLOPP-e_for_the_Analysis_of_Microplastics/17070065/1) is CC BY-NC 4.0. The lab's read-me states no other terms. |
| De Frond et al. 2021, FLOPP-e | Sealed test | 195 | CC BY-NC 4.0 | ❌ | Same as FLOPP. |
| Jung et al. 2018, *Mar. Pollut. Bull.* 127:704 | Sealed test | 800 | Not stated | ❓ treat as no | No data repository or license found. Co-authored by NOAA/NIST/USGS staff; ask whether a public-domain release exists. |
| Primpke et al. 2018, *Anal. Bioanal. Chem.* 410:5131 | Rubber references (9) | 9 used | CC BY 4.0 | ✅ with attribution | Article and ESM are CC BY 4.0 ([PMC6113679](https://pmc.ncbi.nlm.nih.gov/articles/PMC6113679/)). Downloaded from the publisher's ESM 2 spreadsheet (IDs in `rubber_refs.csv`); identical to the copies first found in the Open Specy library. |
| Cowger et al. 2024 (plate reader) | **Excluded** | 0 used | CC BY-NC 4.0 ("other-nc") | ❌ | Zenodo [7772572](https://zenodo.org/record/7772572). Excluded on quality, see below. |

The four original datasets are fetched through the `xpectrass` PyPI package (v0.0.4). The package code is MIT, but that does not change the license of the data it carries.

### Checked and not used

| Source | Why not |
|---|---|
| Granek & Teague (via Open Specy) | CC BY-NC, and rubber spectra cover only 1254–3498 cm⁻¹ (misses the fingerprint region). 1–4 physical items per rubber. |
| Gicquel et al. 2024 (via Open Specy) | The paper is about *generating synthetic* spectra; the ~500 rubber "_ref" spectra are not measurements. No license. |
| microplastiX SpecDB (Zenodo 10149551, CC BY 4.0) | No rubbers. Could add plastic training data later. |
| Davidson et al. 2023, Lake Tahoe (Dryad) | No rubbers; license not stated on the record. |
| SpectralBench community library (CC BY) | Empty as of this check. |
| SLoPP / SLoPP-E | Raman, and "not intended for commercial purposes". |
| Commercial libraries (Thermo, KnowItAll, S.T. Japan) | Paid; licenses typically forbid training models or redistribution. |

## Rubber data: what exists

After license, range and quality checks, usable open rubber FTIR data is tiny:

| Rubber | Usable spectra | Source |
|---|---|---|
| Nitrile (NBR) | 2 | Primpke 2018 |
| Silicone | 2 | Primpke 2018 |
| EPDM | 2 | Primpke 2018 |
| SBR | 1 | Primpke 2018 |
| Neoprene (CR) | 1 | Primpke 2018 |
| Styrene-isoprene (SIS) | 1 | Primpke 2018 |
| FKM / Viton, butyl, PU foam | 0 | — |

That is not enough to train or validate rubber classes, so rubbers are handled by an **unvalidated reference screen** (`spectraiq/rubber.py`), shown in the app as a suggestion only.

### Data problem found: Cowger et al. plate-reader rubbers

Of the Cowger et al. rubber spectra recorded in ATR or transmission mode, 33 passed a basic signal filter (not saturated, some dynamic range). Plotting them showed:

- The four labeled **silicone rubber** have **no** Si–CH₃ band at 1258 cm⁻¹ and **no** Si–O–Si bands at 1010–1090 cm⁻¹. Their bands look like a hydrocarbon. Primpke 2018 and FLOPP-e silicone spectra show all three clearly.
- The **nitrile** and most **natural rubber** spectra are featureless sloping lines. Thick, filled rubber likely blocked transmission.

All were excluded and listed with the reason in `rubber_refs.csv`. Not yet reported to the authors.

## Attribution (required by CC BY / CC BY-NC)

Shown in the app's *Data & licenses* tab and here:

- Villegas-Camacho O. et al. (2024) FTIR-Plastics. *Data in Brief* 55:110612. doi:10.1016/j.dib.2024.110612
- Kedzierski M. et al. (2019) *Chemosphere* 234:242–251. doi:10.1016/j.chemosphere.2019.05.113
- De Frond H., Rubinovitz R., Rochman C.M. (2021) *Anal. Chem.* 93(48):15878–15885. doi:10.1021/acs.analchem.1c02549
- Jung M.R. et al. (2018) *Mar. Pollut. Bull.* 127:704–716. doi:10.1016/j.marpolbul.2017.12.061
- Primpke S., Wirth M., Lorenz C., Gerdts G. (2018) *Anal. Bioanal. Chem.* 410:5131–5141. doi:10.1007/s00216-018-1156-x
- Cowger W. et al., Open Specy library. doi:10.17605/OSF.IO/X7DPZ

## Candidates (proposed, not yet used)

Agents and Michael add possible new datasets here with license evidence. Nothing here is downloaded or used until a task approves it.

| Source | Content | License (evidence) | Added by / date | Status |
|---|---|---|---|---|
| microplastiX SpecDB (Zenodo 10149551) | Microplastic FTIR spectra, no rubbers | CC BY 4.0 (Zenodo record) | Claude, 2026-12-21 | Queued as a 4th lab |

## Path to a commercial version

1. Ask the Kedzierski, Jung and De Frond/Rochman authors for permission (drafts kept privately).
2. Measure your own reference set: about 10 rubber and plastic items per material from 2–3 suppliers, on an ATR-FTIR you have permission to use (not an employer's, see CLAUDE.md rule 5). Data you measure on samples you own is yours.
3. Retrain on CC BY + your own data only, and keep NC sources for a free research build.
