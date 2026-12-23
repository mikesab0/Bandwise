"""Findings script for docs/findings/flopp_pe_blend.md. DEV data only; sealed tests are dropped before anything else.

Reproduces the baseline LOLO fold where Frond (FLOPP) is held out (train on Kedzierski + Villegas dev), finds the FLOPP PE
spectra predicted "PE/PP blend", and measures the bands that separate PE, branched PE and PE + PP:
  1378 CH3 symmetric deformation (PP *and* LDPE short-chain branches), 1368 / 1352 CH2 wag (amorphous PE, both PE types),
  2950 CH3 asymmetric stretch, and the isotactic-PP helix bands 1167, 997, 973, 841 that branched PE does not have.
Run: python experiments/flopp_pe_blend.py [--plot DIR]
"""
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score as bal
from bandwise.data import load, BLEND
from bandwise.core import features, clean, explain, GRID

X, m = load()
dev = (m.split == "dev").to_numpy(); X, m = X[dev], m[dev].reset_index(drop=True)
y = m.label.to_numpy(object); known = m.label.notna().to_numpy(); study = m.study.to_numpy(); typ = m.type.to_numpy(object)
F = features(X, 1, 9)
C_ = np.array([clean(a) for a in X])

def band(c, w, tol=6, half=30):
    """Local peak height above a straight baseline drawn between w-half and w+half (clean() units, 0-1)."""
    k = np.abs(GRID - w) <= tol
    lo, hi = np.interp([w - half, w + half], GRID, c)
    return float((c[k] - np.interp(GRID[k], [w - half, w + half], [lo, hi])).max())

# 1378 needs a tight window: 1368 (PE CH2 wag) is only 10 cm-1 away. Baseline 1340-1400 spans 1352/1368/1378 together,
# so we also report the raw height ratio 1378 / 1368 as a shape measure that does not depend on the baseline.
BANDSET = {"CH3_1378": (1378, 3, 22), "CH2wag_1368": (1368, 3, 22), "PP_1167": (1167, 6, 30), "PP_997": (997, 5, 20),
           "PP_973": (973, 5, 20), "PP_841": (841, 6, 25), "CH3_2950": (2952, 5, 25), "CO_1715": (1715, 15, 45)}
def h(c, w): return float(np.interp(w, GRID, c))
def measure(idx):
    rows = []
    for i in idx:
        c = C_[i]; r = {k: band(c, *v) for k, v in BANDSET.items()}
        r["r1378_1368"] = h(c, 1378) / max(h(c, 1368), 1e-6)
        r["r2950_2915"] = h(c, 2952) / max(h(c, 2915), 1e-6)
        rows.append(r)
    return pd.DataFrame(rows, index=idx)
PP_HELIX = ["PP_1167", "PP_997", "PP_841"]
def pp_helix_count(D, thr=.02): return (D[PP_HELIX] > thr).sum(1)

def fold(held, ytrain=None, drop=None):
    """Baseline model (experiments/run.py): logistic C=0.01, 1st derivative window 9. Returns test idx, pred, margin."""
    yt = y if ytrain is None else ytrain
    trm = known & (study != held)
    if drop is not None: trm &= ~drop
    tr = np.flatnonzero(trm); te = np.flatnonzero(known & (study == held) & np.isin(y, np.unique(yt[tr])))
    mod = LogisticRegression(C=.01, class_weight="balanced", max_iter=3000).fit(F[tr], yt[tr])
    P = mod.predict_proba(F[te]); ps = np.sort(P, 1)
    return tr, te, mod.classes_[P.argmax(1)], ps[:, -1] - ps[:, -2], mod

if __name__ == "__main__":
    tr, te, pred, margin, mod = fold("frond")
    pred, margin = pd.Series(pred, index=te), pd.Series(margin, index=te)
    pe = te[y[te] == "PE"]; bad = pe[pred[pe].to_numpy() == BLEND]; okp = pe[pred[pe].to_numpy() == "PE"]
    print(f"FLOPP dev PE: {len(pe)}; -> blend {len(bad)}; -> PE {len(okp)}; other {len(pe) - len(bad) - len(okp)}")
    C = F[te] @ F[tr].T / F.shape[1]
    lib = lambda lab: pd.Series([C[j, y[tr] == lab].max() for j in range(len(te))], index=te)
    lPE, lBL, lPP = lib("PE"), lib(BLEND), lib("PP")
    print(f"  margin blend-called median {margin[bad].median():.2f}; library best PE {lPE[bad].median():.3f}, blend {lBL[bad].median():.3f}, PP {lPP[bad].median():.3f}")
    print(f"  margin PE-called    median {margin[okp].median():.2f}; library best PE {lPE[okp].median():.3f}, blend {lBL[okp].median():.3f}")
    print("  library nearest neighbour label for the blend-called:",
          pd.Series([y[tr][C[list(te).index(i)].argmax()] for i in bad]).value_counts().to_dict())

    vill = lambda t: np.flatnonzero((study == "villegas") & (typ == t))
    groups = {"FLOPP PE -> blend": bad, "FLOPP PE -> PE": okp,
              "Villegas LDPE": vill("LDPE"), "Villegas HDPE": vill("HDPE"),
              "Kedzierski PE": np.flatnonzero((study == "kedzierski") & (y == "PE")),
              "Kedzierski 'R' (blend class)": np.flatnonzero(y == BLEND),
              "Kedzierski PP": np.flatnonzero((study == "kedzierski") & (y == "PP")),
              "FLOPP PP": np.flatnonzero((study == "frond") & (y == "PP"))}
    M = {g: measure(i) for g, i in groups.items()}
    summ = pd.DataFrame({g: d.median() for g, d in M.items()}).T.round(3); summ.insert(0, "n", [len(i) for i in groups.values()])
    print("\nMedian local band height (0-1 scale above local baseline) and raw ratios:"); print(summ.to_string())
    print("\nShare with >=2 of the 3 PP helix bands (1167, 997, 841) above 0.02:")
    print(pd.Series({g: float((pp_helix_count(d) >= 2).mean()) for g, d in M.items()}).round(2).to_string())
    print("\nexplain() share of PP bands found on FLOPP PE -> blend:")
    print(pd.DataFrame([{b: h_ for b, _, h_, _ in explain(X[i], "PP")} for i in bad], index=bad).mean().round(2).to_string())
    d = M["FLOPP PE -> blend"][["CH3_1378", "r1378_1368", "PP_1167", "PP_997", "PP_841", "CH3_2950", "CO_1715"]]
    d = d.assign(sample=m.sample_id[bad].to_numpy(), margin=margin[bad].round(2).to_numpy(),
                 lib_PE=lPE[bad].round(3).to_numpy(), lib_blend=lBL[bad].round(3).to_numpy())
    print("\nPer-spectrum (FLOPP PE -> blend):"); print(d.round(3).to_string())
    print("\nAll FLOPP predictions -> blend:", pd.Series(y[te][pred.to_numpy() == BLEND]).value_counts().to_dict())

    # What-if A: blend answer needs PP helix evidence (>=2 of 1167/997/841); otherwise fall back to the next class.
    # What-if B: drop Kedzierski 'R' spectra without PP helix evidence from training (they may be branched PE, not a blend).
    print("\nWhat-if (dev LOLO, all three folds):")
    blend_ok = np.zeros(len(y), bool); idx_all = np.arange(len(y)); blend_ok[:] = pp_helix_count(measure(idx_all)) >= 2
    rows = []
    for name, kw, gate in [("as is", {}, False), ("A: blend needs PP helix bands", {}, True),
                           ("B: drop 'R' w/o PP helix from training", {"drop": (y == BLEND) & ~blend_ok}, False)]:
        per, wrong, nblend = {}, 0, 0
        for s in np.unique(study):
            tr_, te_, p_, mg_, mod_ = fold(s, **kw)
            if gate:
                P_ = mod_.predict_proba(F[te_]); o = np.argsort(P_, 1)[:, ::-1]; cl = mod_.classes_
                p_ = np.array([cl[o[j, 1]] if cl[o[j, 0]] == BLEND and not blend_ok[i] else cl[o[j, 0]] for j, i in enumerate(te_)])
            per[s] = bal(y[te_].astype(str), p_.astype(str)); nblend += int((p_ == BLEND).sum())
            if s == "frond": fpe = int(((y[te_] == "PE") & (p_ == BLEND)).sum())
        rows.append(dict(rule=name, lolo_bal=np.mean(list(per.values())), **{k: round(v, 3) for k, v in per.items()},
                         flopp_pe_to_blend=fpe, blend_answers=nblend))
        print("  ", rows[-1])
    print(f"\nKedzierski 'R' with PP helix evidence: {int(blend_ok[y == BLEND].sum())} / {int((y == BLEND).sum())}")

    if "--plot" in sys.argv:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        out = Path(sys.argv[sys.argv.index("--plot") + 1]); out.mkdir(parents=True, exist_ok=True)
        fig, ax = plt.subplots(3, 1, figsize=(11, 11))
        show = ["FLOPP PE -> blend", "FLOPP PE -> PE", "Villegas LDPE", "Villegas HDPE", "Kedzierski 'R' (blend class)", "FLOPP PP"]
        for a, (lo, hi) in zip(ax, [(680, 3600), (1320, 1500), (800, 1200)]):
            for g, col in zip(show, ["C3", "C2", "C1", "C0", "C4", "k"]):
                mu = np.median(C_[groups[g]], 0); k = (GRID >= lo) & (GRID <= hi)
                a.plot(GRID[k], mu[k], col, label=f"{g} (n={len(groups[g])})")
            for w in (1378, 1368, 1352, 1167, 997, 973, 841):
                if lo < w < hi: a.axvline(w, ls=":", c="grey")
            a.invert_xaxis(); a.set_xlabel("cm-1")
        ax[0].legend(fontsize=8); fig.tight_layout(); fig.savefig(out / "flopp_pe_blend.png", dpi=120)
        print("plot ->", out / "flopp_pe_blend.png")
