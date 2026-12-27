"""Villegas PVC audit (dev data only): why do so many Villegas "PVC" training spectra fail `passes_chemistry`?

Never touches the sealed tests: only Villegas, Kedzierski and dev Frond rows are used (no Jung, no FLOPP-e).
Run:  python experiments/villegas_pvc.py   -> prints tables; writes plots to build/findings/ (not committed)
"""
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from bandwise.data import load, passes_chemistry, _h
from bandwise.core import clean, features, GRID

X, m, audit = load(with_audit=True)
# load() drops audit failures and thins Villegas to 60 per type; rebuild the full Villegas PVC set from the raw rows.
import bandwise.data as D
from bandwise.core import to_grid
root = D.find()
v = pd.read_csv(root / "villegas_camacho_2024_c4.csv.xz")
num = [c for c in v.columns if c.replace(".", "", 1).isdigit()]
w = np.array([float(c) for c in num])
vp = v[v.type == "PVC"].reset_index(drop=True)
A = np.array([to_grid(w, r, "transmittance") for r in vp[num].to_numpy(float)])
C = np.array([clean(a) for a in A])

def base(c, b): return min(np.interp([b - 28, b + 28], GRID, c))
def bump(c, b): return _h(c, b) - max(base(c, b), 0)
ok = np.array([passes_chemistry("PVC", a) for a in A])
b1427 = np.array([bump(c, 1427) for c in C]); b1254 = np.array([bump(c, 1254) for c in C])
h700 = np.array([_h(c, 700, 6) for c in C])
why = pd.DataFrame(dict(b1427=b1427 > .08, b1254=b1254 > .08, h700=h700 < .98))
print(f"Villegas PVC raw spectra: {len(A)}; pass {ok.sum()}, fail {(~ok).sum()}")
print("Which condition fails (among failures):")
f = why[~ok]
print(f"  1427 bump <= .08: {(~f.b1427).sum()}   1254 bump <= .08: {(~f.b1254).sum()}   700 band >= .98 (tallest): {(~f.h700).sum()}")
print(f"  only the 700 condition fails: {(f.b1427 & f.b1254 & ~f.h700).sum()}")
print(f"  exact duplicates among Villegas PVC: {pd.DataFrame(A.round(5)).duplicated().sum()}")

# Where is the tallest band in each spectrum? (GRID starts at 680, so the C-Cl stretch 610-690 is mostly cut off.)
top = GRID[[np.argmax(c) for c in C]]
print("Tallest band position, fail vs pass (counts by 20 cm-1 bin, top 6):")
for name, k in [("fail", ~ok), ("pass", ok)]:
    print(" ", name, pd.Series((top[k] // 20 * 20).astype(int)).value_counts().head(6).to_dict())

# Reference PVC from the other dev labs (Kedzierski + dev Frond), and other-class references, for a non-circular comparison.
dev = (m.split == "dev").to_numpy()
other = dev & m.study.isin(["kedzierski", "frond"]).to_numpy()
refs = {}
for lab in ["PVC", "PE", "PP", "PS", "PET", "EVA", "Polyurethane", "Nylon (PA)", "Polycarbonate", "Acrylic", "Cellulose"]:
    k = other & (m.label == lab).to_numpy()
    if k.sum(): refs[lab] = (features(X[k]).mean(0), int(k.sum()))
print("Reference counts (Kedzierski + dev Frond):", {k: n for k, (_, n) in refs.items()})
F = features(A)
R = np.array([r for r, _ in refs.values()]); R = R / np.linalg.norm(R, axis=1, keepdims=True)
S = (F / np.linalg.norm(F, axis=1, keepdims=True)) @ R.T
names = np.array(list(refs))
nearest = names[S.argmax(1)]
print("Nearest reference class (cosine of derivative features):")
for name, k in [("fail", ~ok), ("pass", ok)]:
    print(f"  {name}: {pd.Series(nearest[k]).value_counts().to_dict()}  median cos to PVC {np.median(S[k, list(names).index('PVC')]):.3f}")

# Band table at the task's positions: fraction of spectra with a local peak within 12 cm-1 (peak picker as in explain()).
from bandwise.core import peaks
def has(a, b, tol=12):
    px, _ = peaks(a, 0.015); return len(px) > 0 and np.abs(px - b).min() <= tol
ref_pvc = X[other & (m.label == "PVC").to_numpy()]
rows = []
for b in [1427, 1330, 1254, 1097, 960, 690]:
    rows.append(dict(band=b, fail=np.mean([has(a, b) for a in A[~ok]]), pass_=np.mean([has(a, b) for a in A[ok]]),
                     ref=np.mean([has(a, b) for a in ref_pvc])))
print(pd.DataFrame(rows).round(2).to_string(index=False))

# Height of the 680-700 edge relative to the 1427 band: a saturated / cut-off C-Cl band shows up as a tall edge.
edge = np.array([c[GRID <= 700].max() for c in C])
print(f"Edge 680-700 height (scaled 0-1): fail median {np.median(edge[~ok]):.2f}, pass median {np.median(edge[ok]):.2f}, "
      f"ref median {np.median([clean(a)[GRID <= 700].max() for a in ref_pvc]):.2f}")
# Non-PVC markers in failures: ester C=O (plasticizer) and PE CH2 stretch
co = np.array([bump(c, 1725) for c in C]); ch = np.array([_h(c, 2915) for c in C])
print(f"C=O 1725 bump > .1: fail {np.mean(co[~ok] > .1):.2f}, pass {np.mean(co[ok] > .1):.2f}")
print(f"2915 height: fail median {np.median(ch[~ok]):.2f}, pass median {np.median(ch[ok]):.2f}")

# What would a relaxed check do? (1427 and 1254 bumps only, no 700 condition.)
relaxed = (why.b1427 & why.b1254).to_numpy()
print(f"Relaxed check (drop the 700 condition): pass {relaxed.sum()} / {len(A)}")
# Would the relaxed check let non-PVC dev spectra through as PVC? Apply it to every labeled Kedzierski/Villegas dev spectrum.
lab = m.label.to_numpy(object)
def relaxed_pvc(a):
    c = clean(a); return bump(c, 1427) > .08 and bump(c, 1254) > .08
tr = dev & m.study.isin(["kedzierski", "villegas"]).to_numpy() & m.label.notna().to_numpy() & (m.label != "PVC").to_numpy()
fp = pd.Series([l for a, l in zip(X[tr], lab[tr]) if relaxed_pvc(a)]).value_counts()
print(f"Non-PVC dev training spectra that would pass the relaxed PVC check: {int(fp.sum())} of {int(tr.sum())}", fp.to_dict())

try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    out = ROOT / "build" / "findings"; out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    for a in [clean(x) for x in ref_pvc[:15]]: ax[0].plot(GRID, a, c="k", lw=.5, alpha=.4)
    for i in rng.choice(np.flatnonzero(~ok), min(8, (~ok).sum()), False): ax[0].plot(GRID, C[i], c="r", lw=.7)
    ax[0].set_title("Villegas PVC failing the check (red) vs Kedzierski/Frond PVC (black)")
    for i in rng.choice(np.flatnonzero(ok), min(8, ok.sum()), False): ax[1].plot(GRID, C[i], c="b", lw=.7)
    ax[1].set_title("Villegas PVC passing the check")
    for a_ in ax:
        for b in [1427, 1330, 1254, 960, 690]: a_.axvline(b, c="g", ls=":", lw=.8)
    ax[1].invert_xaxis(); ax[1].set_xlabel("cm-1"); fig.tight_layout(); fig.savefig(out / "villegas_pvc.png", dpi=110)
    print("plot:", out / "villegas_pvc.png")
except Exception as e:
    print("plot skipped:", e)

# Per-cluster diagnostic bands: does each failing group carry the bands of the class it resembles, and no PVC bands?
MARK = {"PS": [3025, 1601, 1492, 756, 698], "Nylon (PA)": [3300, 1635, 1540, 1200], "EVA": [1738, 1239, 1020],
        "PVC": [1427, 1330, 1254, 1097, 960]}
print("\nFraction of spectra with a peak within 12 cm-1, per failing cluster:")
for g in ["PS", "Nylon (PA)", "EVA"]:
    k = np.flatnonzero(~ok & (nearest == g))
    d = {f"{cls}:{b}": round(float(np.mean([has(A[i], b) for i in k])), 2) for cls in [g, "PVC"] for b in MARK[cls]}
    uniq = len(pd.DataFrame(A[k].round(5)).drop_duplicates())
    spread = np.median(1 - np.corrcoef(F[k])[np.triu_indices(len(k), 1)])
    print(f"  {g} (n={len(k)}, unique={uniq}, median 1-r within cluster {spread:.3f}, rows {vp.index[k].min()}-{vp.index[k].max()}):", d)
k = np.flatnonzero(ok); print(f"  pass (n={len(k)}, median 1-r {np.median(1 - np.corrcoef(F[k])[np.triu_indices(len(k), 1)]):.3f})")
print("sample_id examples:", {g: list(vp.sample_id[~ok & (nearest == g)].head(3)) for g in ["PS", "Nylon (PA)", "EVA"]})

# Re-group the failures by evidence instead of nearest class.
#  - water-vapour comb: >= 3 sharp peaks in 1760-1850 cm-1, where no common polymer absorbs (H2O rotation-vibration lines)
#  - nitrile: a peak within 12 cm-1 of 2237 (C#N stretch; acrylonitrile in ABS/SAN)
def npk(a, lo, hi): px, _ = peaks(a, 0.015); return int(((px >= lo) & (px <= hi)).sum())
comb = np.array([npk(a, 1760, 1850) >= 3 for a in A])
cn = np.array([has(a, 2237) for a in A])
styr = np.array([has(a, 1601) and has(a, 1492) and has(a, 698) for a in A])
grp = np.where(~ok & comb, "water-vapour comb", np.where(~ok & cn & styr, "styrenic + nitrile (ABS/SAN-like)",
               np.where(~ok, "other failure", "pass")))
print("\nEvidence groups:", pd.Series(grp).value_counts().to_dict())
print("comb among passing spectra:", int((ok & comb).sum()), "| nitrile among passing:", int((ok & cn).sum()))
k = grp == "other failure"
if k.any():
    mk = {b: round(float(np.mean([has(A[i], b) for i in np.flatnonzero(k)])), 2) for b in [2915, 2848, 1738, 1712, 1465, 1376, 1239, 1020, 720, 1427, 1254]}
    print(f"  other failures (n={k.sum()}): {mk}; median 2915 height {np.median(ch[k]):.2f}; nearest {pd.Series(nearest[k]).value_counts().to_dict()}")
    print(f"  max C=O height (1700-1750) median {np.median([C[i][(GRID>=1700)&(GRID<=1750)].max() for i in np.flatnonzero(k)]):.2f}")
# Signal check for the comb group: how tall is the tallest polymer band (outside the vapour regions) before scaling?
raw_rng = np.array([np.ptp(a[(GRID > 690) & (GRID < 1300)]) for a in A])
print(f"Raw absorbance range 690-1300 (median): comb {np.median(raw_rng[grp=='water-vapour comb']):.3f}, pass {np.median(raw_rng[ok]):.3f}")
pd.DataFrame(dict(sample_id=vp.sample_id, passes=ok, group=grp, nearest=nearest)).to_csv(ROOT / "build" / "findings" / "villegas_pvc_groups.csv", index=False)

# ABS-like group vs Frond ABS (dev) and vs Villegas PS spectra that carry nitrile (the #2 finding).
Fn = F / np.linalg.norm(F, axis=1, keepdims=True)
def unit(v): return v / np.linalg.norm(v)
abs_k = dev & (m.study == "frond").to_numpy() & (m.label == "ABS").to_numpy()
ga = grp == "styrenic + nitrile (ABS/SAN-like)"
vps = v[v.type == "PS"]; Aps = np.array([to_grid(w, r, "transmittance") for r in vps[num].to_numpy(float)])
ps_cn = np.array([has(a, 2237) for a in Aps])
Fps = features(Aps); Fps = Fps / np.linalg.norm(Fps, axis=1, keepdims=True)
print(f"\nFrond ABS dev refs: {abs_k.sum()}; Villegas PS with nitrile: {ps_cn.sum()} of {len(Aps)}")
if abs_k.sum():
    print(f"  ABS-like group, median cos to Frond ABS mean {np.median(Fn[ga] @ unit(features(X[abs_k]).mean(0))):.2f}, "
          f"to Kedzierski/Frond PS mean {np.median(Fn[ga] @ unit(refs['PS'][0])):.2f}")
if ps_cn.sum():
    print(f"  ABS-like group, median cos to Villegas nitrile-PS mean {np.median(Fn[ga] @ unit(Fps[ps_cn].mean(0))):.2f}; "
          f"max cos of each to any nitrile-PS: median {np.median((Fn[ga] @ Fps[ps_cn].T).max(1)):.3f}")
print(f"  within-group median cos {np.median((Fn[ga] @ Fn[ga].T)[np.triu_indices(ga.sum(), 1)]):.3f}")

# Calcium carbonate filler check (carbonate: broad ~1420-1430 asym. stretch overlapping PVC's 1427, sharp ~875 out-of-plane bend).
caco3 = np.array([has(a, 875, 8) for a in A]); ref875 = np.mean([has(a, 875, 8) for a in ref_pvc])
print(f"\nSharp 875 band: passing Villegas PVC {np.mean(caco3[ok]):.2f}, Kedzierski/Frond PVC {ref875:.2f}")
k = ok & caco3
print(f"  passing with 875: median 1254 bump {np.median(b1254[k]):.2f}, 1427 bump {np.median(b1427[k]):.2f}; "
      f"1254 bump > .08 in {np.mean(b1254[k] > .08):.2f}")
