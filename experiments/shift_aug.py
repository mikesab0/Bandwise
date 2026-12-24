"""E7. Shift-only augmentation, DEV data only (queue task, 2026-12-24). The sealed tests (split == "test") are never loaded.

Question: do training copies shifted by a random +-s cm-1 (no baseline, ATR or noise effects) help, without making the
selective metrics of E6 worse? Same protocol as experiments/run.py: leave-one-lab-out, hidden "other material" groups
and dev PMMA/AFL as unknowns, every "not sure" score compared at equal (85%) coverage. The library used for `match`
is always the un-augmented training spectra.

Run:  python experiments/shift_aug.py   -> writes experiments/RESULTS_shift.md and experiments/results_shift.json
"""
import sys, json, time, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score as bal
from bandwise.data import load, OTHER
from bandwise.core import features, explain, GRID

T0 = time.time()
X, m = load()
dev = (m.split == "dev").to_numpy()
X, m = X[dev], m[dev].reset_index(drop=True)           # sealed tests dropped here, before anything else
y = m.label.to_numpy(object); known = m.label.notna().to_numpy()
study = m.study.to_numpy(); typ = m.type.to_numpy(object)
GROUPS = ["M1", "M2", "U2", "PEL", "CE"]
EXTRA_UNK = np.flatnonzero(~known & np.isin(typ, ["PMMA", "AFL"]))
COVER = .85
F0 = features(X, 1, 9)

def shifted(A, s):
    """Move every band by s cm-1 (positive = to higher wavenumber), on the same grid."""
    return np.array([np.interp(GRID, GRID + si, a) for si, a in zip(s, A)])

def shift_aug(copies, s_max, seed):
    rs = np.random.default_rng(seed)
    def f(Xtr, ytr):
        Fa = [features(shifted(Xtr, rs.uniform(-s_max, s_max, len(Xtr))), 1, 9) for _ in range(copies)]
        return np.vstack(Fa), np.concatenate([ytr] * copies)
    return f

def run(aug=None, F=F0):
    def fit_pred(tr, te):
        Ftr, ytr = F[tr], y[tr]
        if aug is not None:
            Fa, ya = aug(X[tr], ytr); Ftr = np.vstack([Ftr, Fa]); ytr = np.concatenate([ytr, ya])
        mod = LogisticRegression(C=.01, class_weight="balanced", max_iter=3000).fit(Ftr, ytr)
        p = mod.predict_proba(F[te]); lab = mod.classes_[p.argmax(1)]; ps = np.sort(p, 1)
        C = F[te] @ F[tr].T / F.shape[1]; ylib = y[tr]
        match = np.array([C[i, ylib == l].max() for i, l in enumerate(lab)])
        return pd.DataFrame(dict(idx=te, pred=lab, prob=ps[:, -1], margin=ps[:, -1] - ps[:, -2], match=match))
    L = []
    for s in np.unique(study):
        tr = np.flatnonzero(known & (study != s)); te = np.flatnonzero(known & (study == s) & np.isin(y, np.unique(y[tr])))
        if len(te): L.append(fit_pred(tr, te).assign(lab=s))
    L = pd.concat(L, ignore_index=True); L["ok"] = L.pred.to_numpy() == y[L.idx]
    U = [fit_pred(np.flatnonzero(known & (typ != g)), np.flatnonzero(typ == g)).assign(lab=g) for g in GROUPS]
    if len(EXTRA_UNK): U.append(fit_pred(np.flatnonzero(known), EXTRA_UNK).assign(lab="PMMA/AFL"))
    U = pd.concat(U, ignore_index=True); U["named"] = U.pred != OTHER
    for D in (L, U):
        D["band"] = [np.mean([e[2] for e in ev]) if (ev := explain(X[i], l)) else np.nan for i, l in zip(D.idx, D.pred)]
    return L, U

def per_lab(L): return {s: round(bal(y[g.idx].astype(str), g.pred.astype(str)), 3) for s, g in L.groupby("lab")}
def rank(v, ref): ref = np.sort(ref); return np.searchsorted(ref, v, side="right") / len(ref)
def at_coverage(L, U, sL, sU):
    t = np.quantile(sL, 1 - COVER); a = sL >= t; u = (sU >= t) & U.named.to_numpy()
    return dict(right_when_answered=float(L.ok[a].mean()), wrong_answers=int((a & ~L.ok).sum()), unknowns_named=float(u.mean()))
def selective(L, U):
    rp = L.prob.to_numpy(); res = []
    for sname, a, b in [("margin", L.margin.to_numpy(), U.margin.to_numpy()),
                        ("model score", L.prob.to_numpy(), U.prob.to_numpy()),
                        ("min(rank score, rank match)", np.minimum(rank(L.prob, rp), rank(L.match, L.match)), np.minimum(rank(U.prob, rp), rank(U.match, L.match)))]:
        for veto in (0, .7):
            va = np.where(L.band.isna() | (L.band >= veto), a, -1.0); vb = np.where(U.band.isna() | (U.band >= veto), b, -1.0)
            res.append(dict(score=sname, band_veto=veto, **at_coverage(L, U, va, vb)))
    return res

VARIANTS = [("none", 0, 0, None), ("1 copy, ±4", 1, 4, 1), ("1 copy, ±4", 1, 4, 2), ("2 copies, ±4", 2, 4, 1), ("1 copy, ±2", 1, 2, 1)]
rows, forced = [], []
for name, copies, smax, seed in VARIANTS:
    L, U = run(None if copies == 0 else shift_aug(copies, smax, seed))
    pl = per_lab(L); lb = float(np.mean(list(pl.values())))
    forced.append(dict(augmentation=name, seed=seed if seed else "-", lolo_balanced=lb, per_lab=", ".join(f"{k} {v}" for k, v in pl.items())))
    rows += [dict(augmentation=name, seed=seed if seed else "-", **r) for r in selective(L, U)]
    print(name, seed, round(lb, 3), pl, f"{time.time()-T0:.0f}s", flush=True)
    json.dump(dict(forced=forced, selective=rows), open(ROOT / "experiments" / "results_shift.json", "w"), indent=1, default=float)

def table(rs, cols):
    s = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    for r in rs: s += "| " + " | ".join(f"{r[c]:.3f}" if isinstance(r[c], float) else str(r[c]) for c in cols) + " |\n"
    return s
md = ["# E7. Shift-only augmentation (dev data only)\n", __doc__.split("Run:")[0].strip().split("\n\n", 1)[1] + "\n",
      f"Dev spectra: {len(y)}. Coverage for selective metrics: {COVER:.0%}.\n",
      "## Forced-answer LOLO balanced accuracy\n", table(forced, ["augmentation", "seed", "lolo_balanced", "per_lab"]),
      "## Selective metrics at equal coverage\n", table(rows, ["augmentation", "seed", "score", "band_veto", "right_when_answered", "wrong_answers", "unknowns_named"]),
      f"\n_Run time {time.time()-T0:.0f} s._\n"]
(ROOT / "experiments" / "RESULTS_shift.md").write_text("\n".join(md))
print("wrote experiments/RESULTS_shift.md", f"{time.time()-T0:.0f}s")
