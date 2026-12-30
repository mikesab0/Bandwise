"""E8: HDPE vs LDPE inside PE. DEV data only; the sealed tests (split == "test") are dropped before anything is computed.

Question: can Bandwise report a PE subtype, and can that be validated leave-one-lab-out?

Two literature band features, no fitted parameters:
- CH3 index: depth of the 2nd-derivative minimum at 1376-1380 cm-1 (CH3 symmetric "umbrella" bend from short-chain
  branches) divided by the depth at 1460-1468 (CH2 scissoring). LDPE has many branches, HDPE few.
- 730/720 ratio: depth at 726-734 over depth at 716-722 (CH2 rocking doublet; the 730 component comes from the
  orthorhombic crystal, so more crystalline HDPE shows it more strongly).
Plus the carbonyl index (1700-1730 over 1460-1468) to check whether oxidation, not branching, makes a CH3 signal.

Run:  python experiments/pe_subtype.py      -> prints a report and writes experiments/pe_subtype.json
"""
import sys, json, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from scipy.signal import savgol_filter
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from bandwise.data import load
from bandwise.core import GRID, clean, features

X, m = load()
dev = (m.split == "dev").to_numpy()
X, m = X[dev], m[dev].reset_index(drop=True)                     # sealed tests gone from here on
pe = (m.label == "PE").to_numpy()
X, m = X[pe], m[pe].reset_index(drop=True)
m["group"] = np.where(m.study == "villegas", "Villegas " + m.type, m.study.str.capitalize() + " " + m.type)
m["subtype"] = np.where(m.type.isin(["HDPE", "LDPE"]), m.type, None)   # only Villegas names a subtype in dev

D2 = -savgol_filter(np.array([clean(a) for a in X]), 7, 2, deriv=2, axis=1)   # positive at band centres
def depth(lo, hi): k = (GRID >= lo) & (GRID <= hi); return D2[:, k].max(1)
ch2 = np.maximum(depth(1460, 1468), 1e-9)
m["ch3_index"] = np.clip(depth(1376, 1380), 0, None) / ch2
m["r730_720"] = np.clip(depth(726, 734), 0, None) / np.maximum(depth(716, 722), 1e-9)
m["carbonyl_index"] = np.clip(depth(1700, 1730), 0, None) / ch2

out = {"n_pe_dev": int(len(m)), "counts": m.groupby("group").size().to_dict(),
       "labs_with_subtype_labels": sorted(m.study[m.subtype.notna()].unique().tolist())}
print("PE dev spectra by group:", out["counts"])
print("dev labs that name a PE subtype:", out["labs_with_subtype_labels"])

feat = ["ch3_index", "r730_720", "carbonyl_index"]
summ = m.groupby("group")[feat].describe(percentiles=[.25, .5, .75]).loc[:, (slice(None), ["25%", "50%", "75%"])].round(3)
print("\nBand features by group (quartiles):\n", summ.to_string())
out["quartiles"] = {g: {f: [float(summ.loc[g, (f, q)]) for q in ["25%", "50%", "75%"]] for f in feat} for g in summ.index}

# Within Villegas only. NOT a validation: one lab, and its repeats are near-identical (see data.py), so any
# within-lab split is optimistic. Reported as an upper bound.
V = m.subtype.notna().to_numpy(); yv = (m.subtype[V] == "LDPE").astype(int).to_numpy()
auc = {f: float(roc_auc_score(yv, m[f][V])) for f in feat}
Fv = features(X[V], 1, 9)
pcv = cross_val_predict(LogisticRegression(C=.01, max_iter=3000), Fv, yv, cv=StratifiedKFold(5, shuffle=True, random_state=0), method="predict_proba")[:, 1]
auc["full-spectrum logistic, random 5-fold (optimistic)"] = float(roc_auc_score(yv, pcv))
out["villegas_auc_LDPE_vs_HDPE"] = auc
print("\nWithin-Villegas AUC, LDPE vs HDPE (upper bound, not LOLO):", {k: round(v, 3) for k, v in auc.items()})

# Transfer view: apply a midpoint cut set on Villegas to the unlabeled labs. Shows what a shipped rule WOULD say;
# there is no truth here, so this is a description, not accuracy.
cut = float((m.ch3_index[V & (m.subtype == "HDPE")].median() + m.ch3_index[V & (m.subtype == "LDPE")].median()) / 2)
m["would_say"] = np.where(m.ch3_index >= cut, "LDPE", "HDPE")
tv = m[~V].groupby("group").would_say.value_counts(normalize=True).unstack(fill_value=0).round(3)
out["villegas_midpoint_cut_ch3"] = cut; out["transfer_share"] = tv.to_dict("index")
print(f"\nCH3-index cut at Villegas midpoint {cut:.3f}; share each unlabeled lab would get:\n", tv.to_string())

# Resolution confound: Villegas is high resolution ("H", ~1 cm-1 points); Kedzierski and FLOPP are "L" (~2 cm-1 points).
# Blur Villegas with a Gaussian line shape and recompute: does low resolution alone make HDPE look branched?
def blur(A, fwhm):
    s = fwhm / 2.355 / 4.0; k = np.arange(-12, 13); g = np.exp(-.5 * (k / s) ** 2); g /= g.sum()
    return np.array([np.convolve(a, g, mode="same") for a in A])
res = []
for fwhm in (0, 4, 8, 12, 16):
    Xb = X[V] if fwhm == 0 else blur(X[V], fwhm)
    d2 = -savgol_filter(np.array([clean(a) for a in Xb]), 7, 2, deriv=2, axis=1)
    dp = lambda lo, hi: d2[:, (GRID >= lo) & (GRID <= hi)].max(1)
    ci = np.clip(dp(1376, 1380), 0, None) / np.maximum(dp(1460, 1468), 1e-9)
    st = m.subtype[V].to_numpy()
    res.append(dict(extra_blur_fwhm=fwhm, hdpe_median=float(np.median(ci[st == "HDPE"])), ldpe_median=float(np.median(ci[st == "LDPE"])),
                    hdpe_called_ldpe=float((ci[st == "HDPE"] >= cut).mean()), ldpe_called_hdpe=float((ci[st == "LDPE"] < cut).mean()),
                    auc=float(roc_auc_score((st == "LDPE").astype(int), ci))))
out["resolution_check"] = res
print("\nVillegas blurred to lower resolution (CH3 index, same cut):\n", pd.DataFrame(res).round(3).to_string(index=False))

# Oxidation confound (NIST/Jung 2018 report weathered HDPE gaining CH3 from chain scission).
rho = m[~V][["ch3_index", "carbonyl_index"]].corr("spearman").iloc[0, 1]
out["unlabeled_spearman_ch3_vs_carbonyl"] = float(rho)
print(f"\nUnlabeled dev PE: Spearman(CH3 index, carbonyl index) = {rho:.3f}")
json.dump(out, open(ROOT / "experiments" / "pe_subtype.json", "w"), indent=1, default=float)
print("wrote experiments/pe_subtype.json")
