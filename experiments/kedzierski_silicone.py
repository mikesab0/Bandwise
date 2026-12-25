"""Findings script for docs/findings/kedzierski_silicone.md. DEV data only; sealed tests are dropped before anything else.

Question: do some Kedzierski "Other material" training spectra show silicone (PDMS)? Checks the bands
  2962 CH3 asym. stretch (with no strong CH2 2915/2850), 1258 Si-CH3 symmetric deformation (sharp),
  1100-1000 Si-O-Si asymmetric stretch (often a doublet near 1080/1010), ~800 Si-C stretch / Si-CH3 rock,
and rule-outs: ester/urethane C=O 1700-1745 and PVC CH2 bend 1427 (PVC also has a band at 1254).
Band positions: Launer & Arkles (2013), Gelest, "Infrared Analysis of Organosilicon Compounds" (cited in core.BAND_SOURCES).

If the Primpke et al. 2018 silicone references are cached (.cache/rubber, built by bandwise.rubber.fetch), it also scores
each spectrum against them (cosine on the model features). Without them it reports band evidence only.
Run: python experiments/kedzierski_silicone.py [--plot DIR]
"""
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from bandwise.data import load, OTHER
from bandwise.core import features, clean, GRID

NAMED = ["M23_080614_315_TM0023E12", "M4_030614_315_TM0011C8", "M14_060614_315_TM0008E11", "M14_060614_500_TM0004E8",
         "M14_060614_500_TM0004E9", "M204_300914_2_TM0032A2", "M204_300914_500_TM0032F12", "M204_300914_500_TM0033A6"]

X, m = load()
dev = (m.split == "dev").to_numpy(); X, m = X[dev], m[dev].reset_index(drop=True)   # sealed tests never enter
C_ = np.array([clean(a) for a in X]); F = features(X, 1, 9)

def band(c, lo, hi, base_lo, base_hi):
    """Highest point in [lo, hi] above a straight baseline between base_lo and base_hi (clean() units), and its position."""
    k = (GRID >= lo) & (GRID <= hi)
    b = np.interp(GRID[k], [base_lo, base_hi], np.interp([base_lo, base_hi], GRID, c))
    d = c[k] - b; j = d.argmax()
    return float(d[j]), float(GRID[k][j])

def width(c, pos, half=40):
    """Full width at half height of the peak at pos, above the local minimum within +-half (cm-1, 4 cm-1 grid)."""
    k = np.abs(GRID - pos) <= half; g, v = GRID[k], c[k]; top = np.interp(pos, GRID, c); hm = (top + v.min()) / 2
    i = np.flatnonzero(g == pos)[0]; l = i; r = i
    while l > 0 and v[l] > hm: l -= 1
    while r < len(v) - 1 and v[r] > hm: r += 1
    return float(g[r] - g[l])

def measure(i):
    c = C_[i]; r = {}
    r["SiCH3_1258"], r["pos_1258"] = band(c, 1250, 1270, 1220, 1295)
    r["w_1258"] = width(c, r["pos_1258"], 30)
    r["SiOSi_1000_1100"], r["pos_SiOSi"] = band(c, 1000, 1100, 940, 1160)
    r["SiC_800"], r["pos_800"] = band(c, 780, 820, 730, 860)
    r["CH3_2962"], _ = band(c, 2955, 2970, 2880, 3020)
    r["CH2_2918"], _ = band(c, 2910, 2925, 2880, 3020)
    r["CO_1700_1745"], _ = band(c, 1700, 1745, 1660, 1790)
    r["PVC_1427"], _ = band(c, 1422, 1432, 1400, 1450)
    return r

def silicone_bands(D, thr=.1):
    """Count of the four silicone bands present (local height > thr), with 1258 required to sit at 1254-1266 and be sharp."""
    s1258 = (D.SiCH3_1258 > thr) & D.pos_1258.between(1254, 1266) & (D.w_1258 <= 24)
    return s1258.astype(int) + (D.SiOSi_1000_1100 > thr) + (D.SiC_800 > thr) + (D.CH3_2962 > D.CH2_2918)

def verdict(r):
    """Rule fixed before looking at the 8 named spectra: all four bands, 1258 sharp, no C=O and no PVC 1427 -> clearly
    silicone; 1258 sharp plus 1+ more band -> unclear (silicone may be a component); otherwise not silicone."""
    sharp = r.SiCH3_1258 > .1 and 1254 <= r.pos_1258 <= 1266 and r.w_1258 <= 24
    clean_ = r.CO_1700_1745 < .1 and r.PVC_1427 < .1
    if r.n_bands == 4 and sharp and clean_: return "clearly silicone"
    if sharp and r.n_bands >= 2: return "unclear (silicone + something else?)"
    return "not silicone"

D = pd.DataFrame([measure(i) for i in range(len(m))]); D["n_bands"] = silicone_bands(D)
D = pd.concat([m[["sample_id", "study", "type", "label"]], D], axis=1)
D["verdict"] = D.apply(verdict, axis=1)

refF = None
p = ROOT / ".cache" / "rubber" / "rubber_primpke.npz"
if p.exists():
    from bandwise.rubber import fetch
    A, refs = fetch(ROOT / ".cache" / "rubber"); s = (refs.label == "Silicone rubber").to_numpy()
    refF = features(A[s], 1, 9); D["cos_silicone_ref"] = (F @ refF.T / F.shape[1]).max(1)
known = m.label.notna().to_numpy() & (m.label != OTHER).to_numpy()
lib = F[known]; ylib = m.label.to_numpy(object)[known]
Cc = F @ lib.T / F.shape[1]
for i in range(len(m)):                                    # never match a spectrum to itself
    if known[i]: Cc[i, np.flatnonzero(known)[:i + 1][-1] == np.flatnonzero(known)] = -1
D["best_plastic"] = ylib[Cc.argmax(1)]; D["best_plastic_match"] = Cc.max(1)

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
cols = ["sample_id", "type", "SiCH3_1258", "pos_1258", "w_1258", "SiOSi_1000_1100", "pos_SiOSi", "SiC_800", "pos_800",
        "CH3_2962", "CH2_2918", "CO_1700_1745", "PVC_1427", "n_bands"] + (["cos_silicone_ref"] if refF is not None else []) + \
       ["best_plastic", "best_plastic_match", "verdict"]
print("== The 8 named spectra"); print(D[D.sample_id.isin(NAMED)][cols].round(3).to_string(index=False))
print("\n== Silicone band count per dev class (share with >=3 of 4 bands, and with all 4)")
g = D.assign(cls=D.label.fillna("unlabeled (" + D.type + ")")).groupby("cls")
print(pd.DataFrame({"n": g.size(), ">=3": g.n_bands.apply(lambda s: (s >= 3).mean()).round(3),
                    "4": g.n_bands.apply(lambda s: (s == 4).mean()).round(3)}).to_string())
print("\n== Every dev spectrum not in the named list with verdict != 'not silicone'")
print(D[~D.sample_id.isin(NAMED) & (D.verdict != "not silicone")][cols].round(3).to_string(index=False))
print("\n== Threshold sensitivity: verdicts of the 8 named at band threshold 0.05 / 0.10 / 0.15 / 0.20 (n_bands)")
N = D.sample_id.isin(NAMED)
for t in [.05, .1, .15, .2]: print(t, silicone_bands(D[N], t).tolist())

if "--plot" in sys.argv:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    out = Path(sys.argv[sys.argv.index("--plot") + 1]); out.mkdir(parents=True, exist_ok=True)
    idx = np.flatnonzero(N.to_numpy()); fig, ax = plt.subplots(len(idx), 1, figsize=(10, 2 * len(idx)), sharex=True)
    for a, i in zip(ax, idx):
        a.plot(GRID, C_[i], lw=.8, label=m.sample_id[i]); a.set_xlim(3600, 680)
        for w in [2962, 1258, 1080, 1010, 790]: a.axvline(w, color="r", lw=.4)
        a.legend(loc="upper left", fontsize=7)
    fig.tight_layout(); fig.savefig(out / "kedzierski_silicone.png", dpi=110); print("plot:", out / "kedzierski_silicone.png")
