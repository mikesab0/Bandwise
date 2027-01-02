"""Fluoropolymer band screen (FKM / PVDF / PTFE). No reference spectra are needed.

UNVALIDATED and PENDING REVIEW by Michael (CLAUDE.md rule 7). It never changes the polymer prediction and is not yet
wired into identify() or the app. The open data has no fluoropolymer spectra, so only false flags on dev could be
measured (docs/findings/fkm_screen.md); sensitivity is checked on synthetic spectra only.

Idea: in a fluoropolymer the C-F stretches (1100-1250 cm-1) are the strongest bands, while C-H stretches are weak
(VDF units) or absent (PTFE) and there is no carbonyl. Esters, carbonates and acetates also absorb strongly near
1150-1250, but they carry a strong C=O band, so a carbonyl veto separates them.
"""
import numpy as np
from .core import GRID, clean, peaks

# Windows (cm-1) and limits on the 0-1 cleaned spectrum (core.clean: max of the usable range = 1).
CF_WIN = (1140, 1225)    # a PEAK must sit here: PTFE ~1150/~1210, PVDF 1171-1182 (FLUORO_SOURCES)
CH_WIN = (2840, 3050)    # aliphatic C-H stretch; VDF CH2 stretches sit near 2980-3025, above the usual 2850-2960
CO_WIN = (1680, 1820)    # carbonyl (esters, carbonates, acetates, urethanes, amides)
CF_MIN, CH_MAX, CO_MAX = 0.90, 0.35, 0.30
# Hint band: CH2 deformation next to CF2 in VDF units. Present in FKM (VDF-based) and PVDF, absent from PTFE.
VDF_BAND, VDF_TOL = 1400, 8

FLUORO_BANDS = {   # position (cm-1): assignment. PENDING REVIEW.
 1205: "CF2 asym. stretch (PTFE ~1200-1210)",
 1150: "CF2 sym. stretch (PTFE ~1150)",
 1180: "CF2 stretch (PVDF / VDF units, 1171-1182)",
 1400: "CH2 deformation next to CF2 (PVDF 1398-1404; FKM 1397)",
 1070: "VDF skeletal band (PVDF 1067-1075), assignment unsettled",
 880: "VDF band (PVDF 876-885), phase-independent",
}
PENDING_REVIEW = set(FLUORO_BANDS)
FLUORO_SOURCES = (
 "PTFE CF2 stretches ~1210/1150 cm-1: review of PTFE thin-film ATR-FTIR, PMC6835360 (open access; read from search "
 "excerpt, full text blocked). "
 "PVDF bands common to alpha/beta/gamma phases at 876-885, 1067-1075, 1171-1182 and 1398-1404 cm-1: Cai et al., "
 "RSC Adv. 2017, 7, 15382, doi:10.1039/C7RA01267E (open access; read from search excerpt). "
 "FKM types told apart by bands at 1397 and 1428 cm-1: Nascimento et al., J. Elastomers Plast. 2024, "
 "doi:10.1177/00952443241283941 (abstract only; open-access status unknown). "
 "C-F absorption 'typically around 1100 cm-1' in fluorinated elastomers: US patent 5,214,102.")


def _max(c, win): k = (GRID >= win[0]) & (GRID <= win[1]); return float(c[k].max())


def screen(A, rule="full"):
    """Returns a dict if the spectrum looks like a fluoropolymer, else None.
    rule="full": strong C-F peak, weak C-H, no carbonyl (the shipped rule). "cf_ch" and "cf_only" are looser variants;
    "window_full" uses the 1100-1250 window maximum instead of a peak. All are kept for experiments/fkm_screen.py."""
    c = clean(A); px, ph = peaks(A, 0.015)
    k = (px >= CF_WIN[0]) & (px <= CF_WIN[1])
    # A true peak, not just the window maximum: on dev, polyether/silica bands near 1090 and PVC's 1254 otherwise
    # leak in at the window edges (docs/findings/fkm_screen.md).
    cf = float(ph[k].max()) if k.any() else 0.0
    if rule == "window_full": cf = _max(c, (1100, 1250))
    ch, co = _max(c, CH_WIN), _max(c, CO_WIN)
    ok = cf >= CF_MIN
    if rule in ("full", "cf_ch", "window_full"): ok &= ch <= CH_MAX
    if rule in ("full", "window_full"): ok &= co <= CO_MAX
    if not ok: return None
    found = {b: (float(px[np.abs(px - b).argmin()]) if len(px) and np.abs(px - b).min() <= 12 else None) for b in FLUORO_BANDS}
    vdf = len(px) > 0 and np.abs(px - VDF_BAND).min() <= VDF_TOL
    hint = "VDF-containing (FKM or PVDF)" if vdf else ("PTFE-like (no C-H)" if ch <= 0.05 else "fluoropolymer, type unclear")
    return dict(flag="Possible fluoropolymer", hint=hint, cf=cf, ch=ch, co=co, bands=found, validated=False)
