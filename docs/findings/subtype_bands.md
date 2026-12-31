# Subtype bands: literature sweep (2026-12-31)

Nightly task "Subtype band literature sweep". **Documentation only**: `core.BANDS` is unchanged and no data was loaded. Michael reviews the chemistry (CLAUDE.md rule 7).

## Read this first: how far the sources were checked
Only web search worked tonight. Direct page fetches were refused for every host tried (PMC, Europe PMC, MDPI, Crossref, arXiv, DTIC, Agilent, Bruker, DTU, Spectroscopy Online, Gelest). That means **no full text was read**. Each position carries a tag:

- **[S]**: the position and assignment appear in the source's own text, as shown in a search excerpt. It is cited, but it has not been checked against the full paper.
- **[S?]**: the position was in a search excerpt, but the excerpt did not show which source it came from. Treat it as [B].
- **[B]**: from general spectroscopy background only. **Uncited.** It must not go into `BANDS` until someone finds a source. Michael to confirm.

Where two sources give different positions, both are listed.

## Ratings at a glance

| Pair | Rating | Main IR evidence | If not clear by IR |
|---|---|---|---|
| Aliphatic PA vs aramid | **clear by IR** | aromatic ring bands (~1610 [B], ~1516 [S]) and amide I ~1650 [S]; aliphatic CH₂ stretches weak or absent [B] | — |
| PA6 / PA6,6 vs PA11/12 | **subtle** | PA11/12 have more CH₂ per amide, so CH₂ (2920/2850) to amide I (1640) intensity is higher [S, qualitative only] | DSC melting point |
| PA6 vs PA6,6 | **needs another method** (or a chemometric model) | small fingerprint differences (900–1300) that also depend on crystal form (α/γ) | DSC melting point |
| HDPE vs LDPE | **clear by IR on fresh material; subtle on weathered** | CH₃ deformation 1378 [S] | DSC |
| LDPE vs LLDPE | **subtle → needs another method** | branch-type bands 772/785/895 (ethyl) [S]; CH₂ rock splitting [S, qualitative] | ¹³C NMR [S] |
| PP homo vs random vs impact copolymer | **subtle** | ethylene bands 733 (isolated/random) and ~720 (longer ethylene runs) [S] | calibrated method or DSC |
| PU ester vs ether | **clear by IR in typical cases** | ether C–O–C ~1110 [S] vs extra ester C=O plus ester C–O | — |
| PET vs PBT vs PETG | **subtle (PET/PBT); needs another method (PETG)** | conformation bands (PET trans glycol 973, 848 [S]); no single marker found | DSC; library match |
| Rigid vs plasticized PVC | **clear by IR** above a few % plasticizer | phthalate ester C=O ~1715–1726 [S], ortho-phenyl 1600/1580 [S] | GC-MS for which phthalate [S] |

## 1. Nylons

| Band (cm⁻¹) | Assignment | Positions per source | Tag |
|---|---|---|---|
| ~3300 | N–H stretch (H-bonded) | secondary amides 3370–3170 (Smith, Spectroscopy XII) | [S] |
| 1630–1680 | amide I (C=O) | ~1640 for aliphatic PAs (Smith, Spectroscopy XI); 1634 for PA6.9 (Polymers 2023) | [S] |
| 1515–1570 | amide II (N–H bend + C–N) | ~1540 (Smith XI); 1542 (PA6.9, Polymers 2023) | [S] |
| 2930 / 2855 | CH₂ stretches | PA6.9 (Polymers 2023) | [S] |
| 1274 | C–N stretch, PA6,6 | Smith XI | [S] |
| 936 / 1200 | crystalline-phase bands, PA6,6 | PA6,6 fibre study (abstract only) | [S] |
| 924 / 1136 | amorphous-phase bands, PA6,6 | same | [S] |
| ~959/928 vs ~975 | PA6 α vs γ form | Rotter & Ishida 1992 is the primary source; positions not seen | [B] |
| 1224 (PA6,6); 1292, 1213 (PA6) | conformation bands that vanish at the Brill transition | RSC Adv. 2025 | [S] |
| ~1650 / ~1516 | aramid amide I / ring mode (Smith marks 1516 "tentative") | Smith XII; aramid nanofibre patent (1650) | [S] |
| ~1610, ~1310, ~820 | aramid ring, amide III, para C–H wag | none found | [B] |

**Disagreement to flag:** in aramid the ~1516 band is assigned to a ring mode (Smith, tentative), but it lies inside the 1515–1570 amide II range. Michael should decide whether Bandwise counts it as amide II.

**Comment.** Crystal form and moisture affect PA6 and PA6,6 bands as much as chemistry does. That matches Bruker's note M98, which separates PA6, 6.6, 6.10 and 6.12 using a chemometric model rather than marker bands (title only seen). The repo's design rule therefore applies: show "type uncertain" plus DSC. The textbook melting points (PA6 ≈ 220 °C, PA6,6 ≈ 260 °C) are [B].

## 2. Polyethylenes

| Band (cm⁻¹) | Assignment | Source | Tag |
|---|---|---|---|
| 1378 | CH₃ symmetric deformation ("umbrella") | ASTM D6645; Smith, Spectroscopy, "Infrared spectra of polymers I" | [S] |
| 1368 | CH₂ wag that overlaps 1378 (usually small effect) | ASTM D6645-18 | [S] |
| 1352 | CH₂ wag, no significant overlap | ASTM D6645-18 | [S] |
| 2019 | CH₂ combination band used to normalise 1378 | ASTM D6645-18 | [S] |
| 772 / 785, 895 | branch CH₂ rock / CH₃ rock; indicate ethyl (butene) branches | ASTM D6645-01(2010) and -18 | [S] |
| 730 / 720 | CH₂ rock doublet (crystalline splitting) | Spectroscopy Online 2025 (HDPE/LDPE/LLDPE column), qualitative | [S] |
| 768 | Irgafos 168 antioxidant, **interferes** with low branch levels | ASTM D6645-18 | [S] |

**Caveat to keep in Bandwise:** in a NIST marine-debris study, ATR-FTIR 1377 sorting agreed with DSC for >80% of HDPE but <40% of samples called LDPE, because photo-oxidative chain scission adds CH₃ ends. This fits last night's E8 result (#10). The 1378 band also reads high for low-MW hydrocarbons and with most pigments (D6645-18).

## 3. Polypropylene grades

| Band (cm⁻¹) | Assignment | Source | Tag |
|---|---|---|---|
| 733 | isolated ("statistical") ethylene in random copolymer; baseline 759–703 | Agilent method 630 (ethylene in EP copolymers) | [S] |
| 1044 | PP reference band for the 733 ratio | Agilent 630 | [S] |
| 732 vs ~1165 | ethylene vs propylene band areas | US patent (EP copolymer) | [S] |
| 720 (ratio to 900) | EPR rubber content in heterophasic (impact) PP | US 9951214 | [S] |
| 695 | sorbitol clarifier, **interferes** with 733 | Agilent 630 | [S] |

Telling homopolymer from random and impact copolymer depends on a weak band beside the strong PP fingerprint, and every method calibrates it against NMR. For Bandwise, at ATR resolution on weathered particles, **subtle**. Note that 720 is also PE's CH₂ rock, so an impact copolymer will look like the "PE/PP blend" class (#3).

## 4. Polyurethane soft segment

| Band (cm⁻¹) | Assignment | Source | Tag |
|---|---|---|---|
| 1110 | aliphatic ether C–O–C (polyether soft segment) | Smith, Spectroscopy XIII (Polyurethanes) | [S] |
| ~1000 | ether band in polyether foam (**differs from 1110**) | a search excerpt; the source page is unclear (likely Smith XIII) | [S?] |
| 1740–1705 | urethane C=O (free/H-bonded split) | Smith, Organic Nitrogen IX | [S] |
| 1250–1200 | urethane C–O | Smith IX | [S] |
| 1755–1735; 1100–1030 | saturated ester C=O; ester O–C–C | Smith (ester "rule of three") | [S] |
| 1150–1160, 1108–1110 | ester O–C–C / C–C(=O)–O | US patent (oil-based polyols) | [S] |

**Disagreement to flag:** the polyether marker appears at 1110 and at ~1000 in what seem to be the same source family. The ester O–C–C band (1100–1030) also overlaps 1110. The practical test is a strong 1110 band with only urethane C=O, versus a stronger, sharper ester C=O near 1730 together with a 1250–1150 ester C–O band. That is "clear in typical cases", but not for mixed polyols. `BANDS["Polyurethane"]` already has 1078 "C-O-C". Its position may need review against the 1110 value; I did not change it.

## 5. Terephthalate polyesters

| Band (cm⁻¹) | Assignment | Source | Tag |
|---|---|---|---|
| 1713–1721 | C=O | Edinburgh Instr. AN_IR02 (1713); Smith (1721) | [S] |
| 1241–1245; 1094–1100 | C–C–O; O–C–C | Edinburgh (1241, 1094); Smith (1245, 1100) | [S] |
| 723 | aromatic C–H out-of-plane | Edinburgh | [S] |
| ~1730 | PBT C=O | a search excerpt; the source page is unclear | [S?] |
| 973; 848 | PET trans O–CH₂–CH₂–O; trans CH₂ rock (crystallinity) | PET/PEN orientation study (RSC) | [S] |
| ~917 | PBT ordered glycol segment | none found | [B] |
| 853/866 ratio | CHDM content in PETG (**Raman**, may not transfer) | RSC author version | [S] |

PET and PBT differ in glycol length (2 vs 4 CH₂). PBT should show stronger aliphatic CH₂ bands [B]. No open source gave a single robust IR marker. Edinburgh describes PBT as compositionally similar to PET and relies on library matching. PETG (PET with CHDM replacing some of the glycol) is expected to look like amorphous PET; that is my inference. **Needs another method:** DSC (PETG is amorphous) [B].

## 6. PVC: rigid vs plasticized

| Band (cm⁻¹) | Assignment | Source | Tag |
|---|---|---|---|
| 1715 (ATR-IR) / 1726 (Raman) | phthalate ester C=O | DEHP-in-PVC diffusion study, *Polymer* 2015 (abstract); DTU FT-Raman phthalate paper (2004) | [S] |
| 1600, 1580 | ortho-disubstituted phenyl | DTU (Raman) | [S] |
| 1040 | ortho-phenyl (Raman); **not specific** in PVC | DTU, and a follow-up that warns of other causes | [S] |
| 1270 / 1120 / 1070 | phthalate ester C–O stretches | none found | [B] |

FTIR measures total phthalate, not which one (Andjelković et al. 2021, ESPR; abstract only). Thermo AN52157 claims screening below 0.1 wt% when other additives don't interfere, but plasticized PVC is typically tens of percent [B]. So **clear by IR**. **Implication for Bandwise:** a plasticized PVC spectrum has a strong ester C=O that `BANDS["PVC"]` does not expect, which may push the model toward EVA or polyester. This is relevant to the Villegas PVC audit (#7) and is a follow-up task.

## Sources (all found by search; open-access status as noted)
- Smith B.C., *Spectroscopy* columns: "Infrared Spectroscopy of Polymers XI (nitrogen polymers)", "XII (polyaramids)", "XIII (polyurethanes)"; "Organic Nitrogen Compounds IX (urethanes)"; and an unsigned 2025 Spectroscopy Online video column on why PE's IR spectrum splits. spectroscopyonline.com, free to read online.
- ASTM D6645-18 and D6645-01(2010), methyl (comonomer) content in PE by IR. Only the free preview pages at standards.iteh.ai were seen. The full standard is paywalled.
- Agilent, Analytical Method 630, "Ethylene in PP copolymers", 5991-0456EN (free app note).
- NIST: ATR-FTIR vs DSC for weathered marine PE, https://www.nist.gov/node/1840766
- PMC6706566 (ASTM method for methyl content, CH₃ in crystalline and amorphous regions), open access
- Polymers 2023, 15, 3166 (PA6.9 ATR-FTIR + chemometrics), https://www.mdpi.com/2073-4360/15/15/3166, open access
- Bruker application note M98, "Differentiation of Polyamides via FT-IR Spectroscopy" (title only seen)
- Rotter G., Ishida H., 1992, FTIR separation of nylon-6 conformations (paywalled; positions not seen)
- RSC Advances 2025, D4RA08523J (nylon Brill transition), open access
- Edinburgh Instruments AN_IR02, "Plastics identification using ATR-FTIR"
- DTU Applied Spectroscopy group, FT-Raman of phthalate esters in PVC (2004), PDF hosted by DTU (authors not seen)
- Andjelković et al. 2021, *Environ. Sci. Pollut. Res.*, doi:10.1007/s11356-021-12724-0
- Thermo Fisher AN52157, phthalate screening by FTIR
- US patents 9951214 and 7662892 (via USPTO full text)

## Safety note
None of tonight's search results contained instructions aimed at the agent.
