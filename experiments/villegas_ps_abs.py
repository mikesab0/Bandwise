"""Findings script for docs/findings/villegas_ps_abs.md. DEV data only; sealed tests are dropped before anything else.

Reproduces the baseline LOLO fold where Villegas is held out (train on Frond + Kedzierski dev), finds the Villegas PS
spectra predicted ABS, and measures the bands that separate PS, HIPS and ABS:
  2237 nitrile C≡N (ABS only), 966 trans-1,4-butadiene =C-H wag and 911 1,2-vinyl =CH2 wag (ABS and HIPS),
  1601/1493/1452/756/698 styrene ring bands (all three).
Run: python experiments/villegas_ps_abs.py [--plot DIR]
"""
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from spectraiq.data import load
from spectraiq.core import features, clean, explain, GRID

X, m = load()
dev = (m.split == "dev").to_numpy(); X, m = X[dev], m[dev].reset_index(drop=True)
y = m.label.to_numpy(object); known = m.label.notna().to_numpy(); study = m.study.to_numpy()
F = features(X, 1, 9)

def band(c, w, tol=6, half=30):
    """Local peak height above a straight baseline drawn between w-half and w+half (clean() units, 0-1)."""
    k = np.abs(GRID - w) <= tol
    lo, hi = np.interp([w - half, w + half], GRID, c)
    base = np.interp(GRID[k], [w - half, w + half], [lo, hi])
    return float((c[k] - base).max())

BANDS = {"CN_2237": 2237, "trans_966": 966, "vinyl_911": 911, "ring_1601": 1601, "ring_1493": 1493,
         "oop_756": 756, "oop_698": 698, "CH3_1376": 1376, "CO_1730": 1730}
def measure(idx):
    rows = []
    for i in idx:
        c = clean(X[i]); r = {k: band(c, w) for k, w in BANDS.items()}; rows.append(r)
    return pd.DataFrame(rows, index=idx)

# Baseline LOLO fold, Villegas held out (same model as experiments/run.py baseline).
tr = np.flatnonzero(known & (study != "villegas")); te = np.flatnonzero(known & (study == "villegas"))
mod = LogisticRegression(C=.01, class_weight="balanced", max_iter=3000).fit(F[tr], y[tr])
P = mod.predict_proba(F[te]); cls = mod.classes_
pred = pd.Series(cls[P.argmax(1)], index=te); ps = np.sort(P, 1)
margin = pd.Series(ps[:, -1] - ps[:, -2], index=te)
C = F[te] @ F[tr].T / F.shape[1]
def best_match(lab): return pd.Series([C[j, y[tr] == lab].max() for j in range(len(te))], index=te)
mPS, mABS = best_match("PS"), best_match("ABS")

vps = te[y[te] == "PS"]; bad = vps[pred[vps].to_numpy() == "ABS"]; okp = vps[pred[vps].to_numpy() == "PS"]
print(f"Villegas dev PS: {len(vps)}; predicted ABS: {len(bad)}; PS: {len(okp)}; other: {len(vps)-len(bad)-len(okp)}")
print(f"  margin (PS->ABS) median {margin[bad].median():.2f}; library best match to PS refs {mPS[bad].median():.3f}, to ABS refs {mABS[bad].median():.3f}")
print(f"  margin (PS->PS)  median {margin[okp].median():.2f}; library PS {mPS[okp].median():.3f}, ABS {mABS[okp].median():.3f}")

groups = {"Villegas PS -> ABS": bad, "Villegas PS -> PS": okp,
          "Kedzierski PS": np.flatnonzero((study == "kedzierski") & (y == "PS")),
          "Frond PS": np.flatnonzero((study == "frond") & (y == "PS")),
          "Frond ABS": np.flatnonzero((study == "frond") & (y == "ABS"))}
summ = {g: measure(i).median().round(3) for g, i in groups.items()}
summ = pd.DataFrame(summ).T; summ.insert(0, "n", [len(i) for i in groups.values()])
print("\nMedian local band height (0-1 scale, above local baseline):"); print(summ.to_string())
thr = 0.02
print(f"\nFraction with band > {thr}:")
print(pd.DataFrame({g: (measure(i) > thr).mean().round(2) for g, i in groups.items()}).T.to_string())
print("\nexplain() hits for ABS bands on the 16:"); 
hits = pd.DataFrame([{b: h for b, _, h, _ in explain(X[i], "ABS")} for i in bad], index=bad)
print(hits.mean().round(2).to_string())
print("\nPer-spectrum (PS->ABS):")
d = measure(bad)[["CN_2237", "trans_966", "vinyl_911", "CH3_1376"]].assign(sample=m.sample_id[bad].to_numpy(),
     margin=margin[bad].round(2).to_numpy(), lib_PS=mPS[bad].round(3).to_numpy(), lib_ABS=mABS[bad].round(3).to_numpy())
print(d.round(3).to_string())

if "--plot" in sys.argv:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    out = Path(sys.argv[sys.argv.index("--plot") + 1]); out.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(3, 1, figsize=(11, 11))
    for a, (lo, hi) in zip(ax, [(680, 3600), (2150, 2330), (860, 1020)]):
        for g, col in zip(groups, ["C3", "C2", "C0", "C9", "k"]):
            mu = np.median([clean(X[i]) for i in groups[g]], 0); k = (GRID >= lo) & (GRID <= hi)
            a.plot(GRID[k], mu[k], col, label=f"{g} (n={len(groups[g])})")
        for w in (2237, 966, 911): 
            if lo < w < hi: a.axvline(w, ls=":", c="grey")
        a.invert_xaxis(); a.set_xlabel("cm-1")
    ax[0].legend(fontsize=8); fig.tight_layout(); fig.savefig(out / "villegas_ps_abs.png", dpi=110)
    print("plot ->", out / "villegas_ps_abs.png")
