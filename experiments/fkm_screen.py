"""E10: fluoropolymer (FKM/PVDF/PTFE) band screen, DEV data only. The sealed tests (split == "test") are never loaded.

No fluoropolymer spectra exist in the open data, so this measures false flags on every dev spectrum (per class and per
lab) for three rule variants, and checks the rule fires on synthetic PTFE-like and VDF-like spectra.
Run:  python experiments/fkm_screen.py
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from bandwise.data import load
from bandwise.core import GRID
from bandwise import fluoro

X, m = load()
dev = (m.split == "dev").to_numpy(); X, m = X[dev], m[dev].reset_index(drop=True)
lab = m.label.fillna("unlabeled (" + m.type.astype(str) + ")")
rows = []
for rule in ["window_full", "cf_only", "cf_ch", "full"]:
    f = np.array([fluoro.screen(a, rule) is not None for a in X])
    rows.append(dict(rule=rule, flagged=int(f.sum()), rate=f.mean()))
    if f.any(): print(rule, pd.Series(lab[f]).value_counts().to_dict(), pd.Series(m.study[f]).value_counts().to_dict())
print(pd.DataFrame(rows).to_string(index=False))
f = np.array([fluoro.screen(a) is not None for a in X])
for s in sorted(m.study.unique()): print(f"  {s}: {int(f[m.study == s].sum())}/{int((m.study == s).sum())}")
for i in np.flatnonzero(f): r = fluoro.screen(X[i]); print("  flagged:", m.sample_id[i], lab[i], r["hint"], round(r["cf"], 2), round(r["ch"], 2), round(r["co"], 2))

def synth(bands):
    return sum(h * np.exp(-0.5 * ((GRID - w) / s) ** 2) for w, h, s in bands) + 0.01
PTFE = synth([(1205, 1.0, 12), (1150, .85, 10), (640, .3, 8)])
VDF = synth([(3022, .05, 10), (2982, .08, 10), (1400, .45, 8), (1180, 1.0, 14), (1070, .35, 10), (880, .5, 6), (840, .3, 6)])
for n, a in [("synthetic PTFE", PTFE), ("synthetic VDF/FKM", VDF)]:
    r = fluoro.screen(a); print(n, "->", r and r["hint"])

# Margin: how much looser could the C-F cutoff be before dev false flags appear? (full rule)
base = fluoro.CF_MIN
for t in [.9, .8, .7, .6, .5]:
    fluoro.CF_MIN = t; f = np.array([fluoro.screen(a) is not None for a in X])
    print(f"CF_MIN {t}: {int(f.sum())} flags", pd.Series(lab[f]).value_counts().to_dict() if f.any() else "")
fluoro.CF_MIN = base
