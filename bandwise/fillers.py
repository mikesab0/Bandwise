"""Filler screen: flags mineral fillers (calcium carbonate, talc, silica) next to the polymer answer.

UNVALIDATED and PENDING REVIEW by Michael (CLAUDE.md rule 7). It never changes the polymer prediction.
There are no filler labels in the open data, so only false-flag rates on dev could be measured
(docs/findings/filler_flags.md). Band sources, per filler, are in FILLER_SOURCES.
"""
import numpy as np
from .core import BANDS, peaks

# position (cm-1): (assignment, tolerance, role). Tolerances are wider for broad bands. A "key" band must be found
# and not explained by the polymer's own bands; a "support" band must only be found (it may overlap the polymer). Grid starts at 680 cm-1,
# so talc 669 and the 450-470 Si-O bends cannot be used.
FILLER_BANDS = {
 "Calcium carbonate": {1420: ("carbonate asym. stretch (nu3), broad", 25, "support"),
                       875: ("carbonate out-of-plane bend (nu2)", 6, "key"), 712: ("carbonate in-plane bend (nu4)", 5, "support")},
 "Talc": {3676: ("Mg3-OH stretch, sharp", 6, "key"), 1015: ("Si-O-Si stretch", 12, "support")},
 "Silica": {1090: ("Si-O-Si asym. stretch, broad", 30, "key"), 800: ("Si-O-Si sym. stretch", 12, "key")},
}
# Silica is listed but OFF: on dev it fired on 224/274 PP spectra (PP has its own bands near 1100 and 808) and on 7/15
# Frond "Rubber (filled)" spectra. See docs/findings/filler_flags.md.
ENABLED = {"Calcium carbonate", "Talc"}
PENDING_REVIEW = set(FILLER_BANDS)
FILLER_SOURCES = {
 "Calcium carbonate": "Minerals 2020, 10(7), 628 (MDPI, open access): calcite nu3 ~1425, nu2 875, nu4 712 cm-1. "
                      "nu3 is reported between ~1410 and ~1450 depending on sample, hence the wide tolerance.",
 "Talc": "FAO/JECFA talc monograph (major IR peaks ~1015 and ~450 cm-1), https://www.fao.org/4/W6355E/w6355e13.htm; "
         "US patent 7,794,625 (natural talc: 3678 Mg3-OH, 1018 Si-O-Si, 669 Mg-O-Si cm-1).",
 "Silica": "Si-O-Si asym. stretch in the 1250-950 region (~1060-1100) and sym. stretch ~795-800 cm-1; shifts lower in "
           "filled rubber. RSC Adv. 2022, d2ra02747j (open access review, band table not yet checked); Socrates (2001).",
}
# A filler band closer than this to one of the polymer's own bands is "claimed" by the polymer and does not count.
CLAIM_TOL = 10

def _claimed(b, label):
    own = [w for w, why in BANDS.get(label, {}).items() if "filler" not in why]
    return any(abs(w - b) <= CLAIM_TOL for w in own)

def screen(A, label=None, prominence=0.015, rule="roles", fillers=None):
    """Possible fillers for a spectrum whose polymer is `label`. Returns a list of dicts (empty if none).
    rule="roles": every band found, key bands not explained by `label`'s bands (the shipped rule).
    rule="all_unclaimed" / "naive": stricter / looser variants, kept for experiments/filler_flags.py."""
    px, _ = peaks(A, prominence); out = []
    for name in (ENABLED if fillers is None else fillers):
        rows = []
        for b, (why, tol, role) in FILLER_BANDS[name].items():
            d = np.abs(px - b); hit = len(px) > 0 and d.min() <= tol
            rows.append(dict(band=b, why=why, role=role, found=float(px[d.argmin()]) if hit else None, claimed=_claimed(b, label)))
        need_free = {"roles": lambda r: r["role"] == "key", "all_unclaimed": lambda r: True, "naive": lambda r: False}[rule]
        if all(r["found"] is not None and not (need_free(r) and r["claimed"]) for r in rows):
            out.append(dict(filler=name, bands=rows))
    return out
