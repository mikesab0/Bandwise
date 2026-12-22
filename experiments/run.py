"""Training experiments on DEV data only. The sealed tests (split == "test") are never loaded into any metric here.

Protocol
- Leave-one-lab-out (LOLO): train on two dev labs, predict the third (only classes seen in training).
- Unknowns: hide each Kedzierski "other material" group in turn (M1, M2, U2, PEL, CE), train on the rest, and count how
  often the hidden group gets a confident *named* answer. Dev PMMA/AFL spectra (never labeled) are added as unknowns.
- Selective metrics are compared at equal coverage: the threshold is set so the model answers 85% of LOLO spectra.

Run:  python experiments/run.py            -> writes experiments/RESULTS.md and experiments/results.json
"""
import sys, json, time, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import balanced_accuracy_score as bal
from spectraiq.data import load, OTHER
from spectraiq.core import features, explain, GRID, BANDS

T0 = time.time()
X, m = load()
dev = (m.split == "dev").to_numpy()
X, m = X[dev], m[dev].reset_index(drop=True)
y = m.label.to_numpy(object); known = m.label.notna().to_numpy()
study = m.study.to_numpy(); typ = m.type.to_numpy(object)
GROUPS = ["M1", "M2", "U2", "PEL", "CE"]
EXTRA_UNK = np.flatnonzero(~known & np.isin(typ, ["PMMA", "AFL"]))
COVER = .85
out = {"protocol": __doc__.strip().splitlines()[2:6], "n_dev": int(len(y))}
md = []

def logreg(C=.01): return lambda: LogisticRegression(C=C, class_weight="balanced", max_iter=3000)

def run(make, F, aug=None):
    """Returns LOLO predictions (known) and unknown predictions, each with prob / match / margin."""
    def fit_pred(tr, te):
        Ftr, ytr = F[tr], y[tr]
        if aug is not None:
            Xa, ya = aug(X[tr], ytr); Ftr = np.vstack([Ftr, Xa]); ytr = np.concatenate([ytr, ya])
        mod = make().fit(Ftr, ytr)
        p = mod.predict_proba(F[te]) if hasattr(mod, "predict_proba") else None
        lab = mod.classes_[p.argmax(1)]; ps = np.sort(p, 1)
        C = F[te] @ F[tr].T / F.shape[1]; ylib = y[tr]
        match = np.array([C[i, ylib == l].max() for i, l in enumerate(lab)])
        return pd.DataFrame(dict(idx=te, pred=lab, prob=ps[:, -1], margin=ps[:, -1] - ps[:, -2], match=match))
    L = []
    for s in np.unique(study):
        tr = np.flatnonzero(known & (study != s)); te = np.flatnonzero(known & (study == s) & np.isin(y, np.unique(y[tr])))
        if len(te): L.append(fit_pred(tr, te).assign(lab=s))
    L = pd.concat(L, ignore_index=True); L["ok"] = L.pred.to_numpy() == y[L.idx]
    U = []
    for g in GROUPS:
        tr = np.flatnonzero(known & (typ != g)); te = np.flatnonzero(typ == g); U.append(fit_pred(tr, te).assign(lab=g))
    if len(EXTRA_UNK): U.append(fit_pred(np.flatnonzero(known), EXTRA_UNK).assign(lab="PMMA/AFL"))
    U = pd.concat(U, ignore_index=True); U["named"] = U.pred != OTHER
    return L, U

def lolo_bal(L): return float(np.mean([bal(y[g.idx].astype(str), g.pred.astype(str)) for _, g in L.groupby("lab")]))

def at_coverage(L, U, sL, sU, cover=COVER):
    t = np.quantile(sL, 1 - cover)
    a = sL >= t; u = (sU >= t) & U.named.to_numpy()
    return dict(threshold=float(t), answered=float(a.mean()), right_when_answered=float(L.ok[a].mean()),
                wrong_answers=int((a & ~L.ok).sum()), unknowns_named=float(u.mean()))

def rank(v, ref):  # empirical CDF of v against reference distribution
    ref = np.sort(ref); return np.searchsorted(ref, v, side="right") / len(ref)

def table(rows, cols):
    s = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    for r in rows: s += "| " + " | ".join(f"{r[c]:.3f}" if isinstance(r[c], float) else str(r[c]) for c in cols) + " |\n"
    return s

# ------------------------------------------------------------------ baseline (production settings)
F0 = features(X, 1, 9)
L0, U0 = run(logreg(.01), F0)
base = dict(lolo_balanced=lolo_bal(L0), lolo_accuracy=float(L0.ok.mean()))
cur = (L0.prob >= .62) & (L0.match >= .82); cu = (U0.prob >= .62) & (U0.match >= .82) & U0.named
base["current_rule"] = dict(answered=float(cur.mean()), right_when_answered=float(L0.ok[cur].mean()),
                            wrong_answers=int((cur & ~L0.ok).sum()), unknowns_named=float(cu.mean()))
out["baseline"] = base; print("baseline", base, f"{time.time()-T0:.0f}s", flush=True)
md.append(f"# SpectraIQ training experiments\n\nDev data only ({len(y)} spectra, 3 labs). Sealed tests untouched.\n"
          f"LOLO = leave-one-lab-out. Selective metrics at {COVER:.0%} coverage unless noted.\n\n"
          f"## Baseline (production: 1st derivative, window 9, logistic C=0.01)\n\n"
          f"- LOLO balanced accuracy, forced to answer: **{base['lolo_balanced']:.3f}** (plain accuracy {base['lolo_accuracy']:.3f})\n"
          f"- Current rule (prob ≥ 0.62 and match ≥ 0.82): answers {cur.mean():.1%}, right {L0.ok[cur].mean():.1%}, "
          f"{int((cur & ~L0.ok).sum())} wrong answers; **unknowns given a named answer: {cu.mean():.1%}**\n")

# ------------------------------------------------------------------ E1: literature band veto
def band_frac(idx, labels):
    f = []
    for i, l in zip(idx, labels):
        ev = explain(X[i], l); f.append(np.mean([e[2] for e in ev]) if ev else np.nan)
    return np.array(f)
L0["band"] = band_frac(L0.idx, L0.pred); U0["band"] = band_frac(U0.idx, U0.pred)
e1 = []
for name, Ls, Us in [("right answers", L0[L0.ok], None), ("wrong answers", L0[~L0.ok], None), ("unknowns (named)", U0[U0.named], None)]:
    b = Ls.band.dropna(); e1.append(dict(group=name, n=len(Ls), with_bands=len(b), mean_bands_found=float(b.mean()) if len(b) else float("nan"),
                                          share_below_60pct=float((b < .6).mean()) if len(b) else float("nan")))
veto = []
for v in [0, .5, .6, .7, .8]:
    okb = lambda D: D.band.isna() | (D.band >= v)
    a = cur & okb(L0); u = (U0.prob >= .62) & (U0.match >= .82) & U0.named & okb(U0)
    veto.append(dict(min_bands=v, answered=float(a.mean()), right_when_answered=float(L0.ok[a].mean()),
                     wrong_answers=int((a & ~L0.ok).sum()), unknowns_named=float(u.mean())))
out["E1_band_veto"] = dict(separation=e1, veto=veto)
md.append("## E1. Literature band veto\n\nDoes the share of expected bands found separate right answers from wrong ones and unknowns?\n\n"
          + table(e1, ["group", "n", "with_bands", "mean_bands_found", "share_below_60pct"])
          + "\nCurrent rule plus a veto (no answer if fewer than *min_bands* of the expected bands are found; classes with no band list are not vetoed):\n\n"
          + table(veto, ["min_bands", "answered", "right_when_answered", "wrong_answers", "unknowns_named"]))
print("E1 done", f"{time.time()-T0:.0f}s", flush=True)

# ------------------------------------------------------------------ E2/E3: preprocessing x model
grid = []
for d in (1, 2):
    for w in (9, 15, 21):
        F = features(X, d, w)
        for C in (.003, .01, .03, .1):
            L, U = run(logreg(C), F)
            r = dict(features=f"deriv {d}, win {w}", model=f"logistic C={C}", lolo_balanced=lolo_bal(L))
            r.update(at_coverage(L, U, L.prob.to_numpy(), U.prob.to_numpy())); grid.append(r)
            print(r["features"], r["model"], round(r["lolo_balanced"], 3), round(r["unknowns_named"], 3), f"{time.time()-T0:.0f}s", flush=True)
for name, mk in [("SVM linear C=0.01", lambda: SVC(kernel="linear", C=.01, probability=True, class_weight="balanced", random_state=0)),
                 ("SVM rbf C=10", lambda: SVC(C=10, probability=True, class_weight="balanced", random_state=0)),
                 ("kNN k=5", lambda: KNeighborsClassifier(5, weights="distance", metric="cosine"))]:
    L, U = run(mk, F0); r = dict(features="deriv 1, win 9", model=name, lolo_balanced=lolo_bal(L))
    r.update(at_coverage(L, U, L.prob.to_numpy(), U.prob.to_numpy())); grid.append(r)
    print(name, round(r["lolo_balanced"], 3), f"{time.time()-T0:.0f}s", flush=True)
out["E2_E3_grid"] = grid
gs = sorted(grid, key=lambda r: -r["lolo_balanced"])
md.append("## E2–E3. Preprocessing and classifier\n\nSorted by LOLO balanced accuracy (forced). Selective columns use the model score alone.\n\n"
          + table(gs, ["features", "model", "lolo_balanced", "right_when_answered", "wrong_answers", "unknowns_named"]))

# ------------------------------------------------------------------ E4: which "not sure" score rejects unknowns best
rL, rU = L0.prob.to_numpy(), U0.prob.to_numpy()
scores = {
    "model score": (L0.prob, U0.prob),
    "library match": (L0.match, U0.match),
    "margin (top1 - top2)": (L0.margin, U0.margin),
    "min(rank score, rank match)": (np.minimum(rank(L0.prob, rL), rank(L0.match, L0.match)), np.minimum(rank(U0.prob, rL), rank(U0.match, L0.match))),
    "min(rank score, rank match, bands)": (np.minimum(np.minimum(rank(L0.prob, rL), rank(L0.match, L0.match)), L0.band.fillna(1)),
                                           np.minimum(np.minimum(rank(U0.prob, rL), rank(U0.match, L0.match)), U0.band.fillna(1))),
}
e4 = []
for name, (a, b) in scores.items():
    for cov in (.75, .85):
        r = dict(score=name, coverage=cov); r.update(at_coverage(L0, U0, np.asarray(a, float), np.asarray(b, float), cov)); e4.append(r)
out["E4_reject_scores"] = e4
md.append("## E4. Which score best says \"not sure\"?\n\nSame baseline model; each score thresholded to the same coverage.\n\n"
          + table(e4, ["score", "coverage", "right_when_answered", "wrong_answers", "unknowns_named"]))
print("E4 done", f"{time.time()-T0:.0f}s", flush=True)

# ------------------------------------------------------------------ E5: augmentation
rng = np.random.default_rng(0); g = (GRID - GRID.mean()) / (GRID.max() - GRID.min())
def augment(copies, baseline=True, atr=True, noise=True, shift=True):
    def f(Xtr, ytr):
        out_X, out_y = [], []
        for _ in range(copies):
            A = Xtr.copy(); sd = A.std(1, keepdims=True)
            if baseline: A = A + sd * (rng.normal(0, .5, (len(A), 1)) + rng.normal(0, .5, (len(A), 1)) * g + rng.normal(0, .3, (len(A), 1)) * g ** 2)
            if atr: A = A * (GRID / 1000.0) ** rng.uniform(-.6, .6, (len(A), 1))      # wavelength-dependent depth (ATR vs transmission)
            if shift:
                s = rng.uniform(-4, 4, len(A)); A = np.array([np.interp(GRID, GRID + si, a) for si, a in zip(s, A)])
            if noise: A = A + sd * rng.normal(0, .01, A.shape)
            out_X.append(features(A, 1, 9)); out_y.append(ytr)
        return np.vstack(out_X), np.concatenate(out_y)
    return f
e5 = []
for name, ag in [("none", None), ("1 copy, all effects", augment(1)), ("2 copies, all effects", augment(2)),
                 ("2 copies, no ATR effect", augment(2, atr=False)), ("2 copies, no shift", augment(2, shift=False))]:
    L, U = run(logreg(.01), F0, ag); r = dict(augmentation=name, lolo_balanced=lolo_bal(L))
    r.update(at_coverage(L, U, L.prob.to_numpy(), U.prob.to_numpy())); r["per_lab"] = {s: round(bal(y[gg.idx].astype(str), gg.pred.astype(str)), 3) for s, gg in L.groupby("lab")}
    e5.append(r); print("aug", name, round(r["lolo_balanced"], 3), r["per_lab"], f"{time.time()-T0:.0f}s", flush=True)
out["E5_augmentation"] = e5
md.append("## E5. Augmentation (training copies with simulated baseline, ATR depth, shift and noise)\n\n"
          + table([{**r, "per_lab": ", ".join(f"{k} {v}" for k, v in r["per_lab"].items())} for r in e5],
                  ["augmentation", "lolo_balanced", "per_lab", "right_when_answered", "unknowns_named"]))


# ------------------------------------------------------------------ E6: combine the winners
e6 = []
for aname, ag in [("no augmentation", None), ("augmentation (1 copy)", augment(1))]:
    L, U = (L0, U0) if ag is None else run(logreg(.01), F0, ag)
    if "band" not in L: L["band"] = band_frac(L.idx, L.pred); U["band"] = band_frac(U.idx, U.pred)
    rp = L.prob.to_numpy()
    for sname, a, b in [("min(rank score, rank match)", np.minimum(rank(L.prob, rp), rank(L.match, L.match)), np.minimum(rank(U.prob, rp), rank(U.match, L.match))),
                        ("model score", L.prob.to_numpy(), U.prob.to_numpy()),
                        ("margin", L.margin.to_numpy(), U.margin.to_numpy())]:
        for veto in (0, .7):
            va = np.where(L.band.isna() | (L.band >= veto), a, -1.0); vb = np.where(U.band.isna() | (U.band >= veto), b, -1.0)
            r = dict(augmentation=aname, score=sname, band_veto=veto); r.update(at_coverage(L, U, va, vb)); e6.append(r)
out["E6_combined"] = e6
e6s = sorted(e6, key=lambda r: (r["wrong_answers"] + 100 * r["unknowns_named"]))
md.append("## E6. Combined (85% coverage)\n\nSorted by wrong answers + unknowns named.\n\n"
          + table(e6s, ["augmentation", "score", "band_veto", "right_when_answered", "wrong_answers", "unknowns_named"]))
print("E6 done", f"{time.time()-T0:.0f}s", flush=True)

# ------------------------------------------------------------------ per-lab detail of baseline errors
err = L0[~L0.ok].assign(true=lambda d: y[d.idx]).groupby(["lab", "true", "pred"]).size().sort_values(ascending=False).head(15)
md.append("## Baseline: most common LOLO confusions\n\n| lab | true | predicted | n |\n|---|---|---|---|\n"
          + "".join(f"| {a} | {b} | {c} | {n} |\n" for (a, b, c), n in err.items()))
md.append(f"\n_Run time {time.time()-T0:.0f} s._\n")
(ROOT / "experiments" / "RESULTS.md").write_text("\n".join(md))
json.dump(json.loads(json.dumps(out, default=float)), open(ROOT / "experiments" / "results.json", "w"), indent=1)
print("wrote experiments/RESULTS.md", f"{time.time()-T0:.0f}s")
