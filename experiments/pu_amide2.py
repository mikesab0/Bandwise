"""PU amide II (expected 1530 cm-1) is often marked missing. Where is it really? DEV data only.

For every dev Polyurethane spectrum: the peaks the app's `explain()` sees (core.peaks, prominence 0.015) in 1480-1580,
the local absorbance maximum there, and whether amide II is a resolved peak or a shoulder (2nd-derivative minimum).
Then: how many PU spectra would gain 1530 at wider tolerances, and how many NON-PU dev spectra would also "find" a
PU amide II band (the cost of a looser tolerance: the band veto gets weaker for wrong answers).
Sealed tests (split == "test") are never loaded.

Run:  python experiments/pu_amide2.py   -> prints tables used in docs/findings/pu_amide2.md
"""
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy.signal import savgol_filter
from bandwise.data import load
from bandwise.core import peaks, clean, explain, GRID, BANDS

X, m = load()
dev = (m.split == "dev").to_numpy()
X, m = X[dev], m[dev].reset_index(drop=True)
PU = np.flatnonzero(m.label.to_numpy(object) == "Polyurethane")
B = 1530

def window(px, lo=1480, hi=1580): return [int(p) for p in px if lo <= p <= hi]

def d2_min(A, lo=1490, hi=1570):
    """Band centre from the 2nd derivative (finds shoulders that peak picking misses)."""
    d2 = savgol_filter(clean(A), 9, 2, deriv=2); k = (GRID >= lo) & (GRID <= hi)
    return float(GRID[k][d2[k].argmin()])

def fwhm(A, centre):
    c = clean(A); i = int(np.abs(GRID - centre).argmin()); h = c[i]
    base = min(c[max(i - 15, 0)], c[min(i + 15, len(c) - 1)]); half = base + (h - base) / 2
    l = i; r = i
    while l > 0 and c[l] > half: l -= 1
    while r < len(c) - 1 and c[r] > half: r += 1
    return float(GRID[r] - GRID[l])

rows = []
for i in PU:
    px, _ = peaks(X[i], 0.015); w = window(px); c = clean(X[i])
    k = (GRID >= 1490) & (GRID <= 1570); amax = float(GRID[k][c[k].argmax()])
    ev = {b: hit for b, _, hit, _ in explain(X[i], "Polyurethane")}
    near = min(w, key=lambda p: abs(p - B)) if w else None
    rows.append(dict(sample=m.sample_id[i], study=m.study[i], peaks_1480_1580=" ".join(map(str, w)) or "-",
                     nearest=near, abs_max_1490_1570=amax, d2_centre=d2_min(X[i]), fwhm=fwhm(X[i], d2_min(X[i])),
                     aromatic_1597=bool(any(abs(p - 1597) <= 8 for p in px)), ring_1510=bool(any(abs(p - 1510) <= 6 for p in px)),
                     found_tol12=ev[B], bands_found=f"{sum(ev.values())}/{len(ev)}"))
R = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print("== Dev PU spectra ==\n" + R.to_string(index=False))

# tolerance sweep: PU recall vs. non-PU "false finds"
others = np.flatnonzero(m.label.notna().to_numpy() & (m.label.to_numpy(object) != "Polyurethane"))
P = {i: peaks(X[i], 0.015)[0] for i in np.concatenate([PU, others])}
def has(i, b, tol): p = P[i]; return len(p) > 0 and np.abs(p - b).min() <= tol
sweep = []
for centre in (1530, 1525, 1535):
    for tol in (12, 16, 20, 25):
        fp = pd.Series([has(i, centre, tol) for i in others]).groupby(m.label[others].to_numpy()).mean()
        sweep.append(dict(centre=centre, tol=tol, pu_found=f"{sum(has(i, centre, tol) for i in PU)}/{len(PU)}",
                          non_pu_found=round(float(np.mean([has(i, centre, tol) for i in others])), 3),
                          window=f"{centre - tol}-{centre + tol}",
                          worst=", ".join(f"{k} {v:.2f}" for k, v in fp.sort_values(ascending=False).head(3).items())))
print("\n== Tolerance sweep (dev) ==\n" + pd.DataFrame(sweep).to_string(index=False))

# all PU bands at tol 12: which others are missed?
miss = pd.DataFrame([{b: hit for b, _, hit, _ in explain(X[i], "Polyurethane")} for i in PU]).mean()
print("\n== Share of dev PU spectra where each expected band is found (tol 12) ==\n" + miss.round(2).to_string())
