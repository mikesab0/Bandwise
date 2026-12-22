"""Train SpectraIQ, set the "not sure" cutoff on dev data, then score the sealed tests.

Rule (experiments/RESULTS.md, E6 winner): answer only when the top1-top2 model-score margin clears a cutoff
chosen here on dev data, and, for classes with a band list, at least core.MIN_BANDS of the expected bands are found."""
import json, joblib, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.metrics import balanced_accuracy_score as bal
from .data import load, find, ROOT, OTHER
from .core import features, band_fraction, MIN_BANDS
from . import rubber
DERIV, WIN = 1, 9
mk = lambda: LogisticRegression(C=.01, class_weight="balanced", max_iter=3000)
def score(mod, LF, Ly, F):
    """Predicted label, model score, library match (same class) and top1-top2 margin."""
    p = mod.predict_proba(F); lab = mod.classes_[p.argmax(1)]; C = F @ LF.T / F.shape[1]; ps = np.sort(p, 1)
    return lab, p.max(1), np.array([C[i, Ly == l].max() for i, l in enumerate(lab)]), ps[:, -1] - ps[:, -2]
def bands_ok(X, lab):
    """True where the predicted class has no band list or at least MIN_BANDS of its bands are found."""
    return np.array([(f is None) or f >= MIN_BANDS for f in (band_fraction(a, l) for a, l in zip(X, lab))])
def build():
    out = ROOT / "build"; out.mkdir(exist_ok=True)
    X, m, audit = load(with_audit=True); audit.drop(columns=["env"]).to_csv(out / "label_audit.csv", index=False); F = features(X, DERIV, WIN); y = m.label.to_numpy(object)
    known = m.label.notna().to_numpy(); dev = (m.split == "dev").to_numpy(); D = np.flatnonzero(dev & known)
    # --- cutoffs: every dev spectrum is predicted by a model that has not seen its lab (or its fold, if one lab only)
    R = pd.DataFrame(index=D, columns=["p", "prob", "match", "margin"])
    for a, b in StratifiedKFold(5, shuffle=True, random_state=0).split(D, y[D]):
        a, b = D[a], D[b]; R.loc[b] = np.array(score(mk().fit(F[a], y[a]), F[a], y[a], F[b]), object).T
    for s in m.study[D].unique():
        te = D[m.study[D] == s]; tr = D[m.study[D] != s]; te = te[np.isin(y[te], np.unique(y[tr]))]
        R.loc[te] = np.array(score(mk().fit(F[tr], y[tr]), F[tr], y[tr], F[te]), object).T
    R["ok"] = R.p.to_numpy() == y[D]; R = R.astype({"prob": float, "match": float, "margin": float}); R["bands"] = bands_ok(X[D], R.p.to_numpy())
    # unknowns: hide each "other" group in turn, retrain, and see whether it gets a confident named answer
    U, UI = [], []
    for g in ["M1", "M2", "U2", "PEL", "CE"]:
        te = D[m.type[D] == g]; tr = D[m.type[D] != g]; U.append(np.array(score(mk().fit(F[tr], y[tr]), F[tr], y[tr], F[te]), object).T); UI.append(te)
    U = np.vstack(U); UI = np.concatenate(UI); un, ug = U[:, 0] != OTHER, U[:, 3].astype(float); ub = bands_ok(X[UI], U[:, 0])
    model = mk().fit(F[D], y[D]); best = None
    print("dev accuracy with every answer accepted:", round(R.ok.mean(), 3), "| unknowns given a named answer:", round(un.mean(), 3))
    for tg in np.arange(0, .96, .01):
        k = (R.margin >= tg) & R.bands; fa = (un & (ug >= tg) & ub).mean()
        val = (k & R.ok).mean() - 3 * (k & ~R.ok).mean() - .5 * fa      # a wrong answer costs 3x what a right one earns
        if best is None or val > best[0]: best = (val, tg, k.mean(), R.ok[k].mean(), int((k & ~R.ok).sum()), fa)
    print("cutoff (value, margin, coverage, accuracy, wrong answers, unknowns wrongly named):", np.round(best, 3))
    tg = round(float(best[1]), 2)
    bundle = dict(model=model, lib_F=F[D].astype("f4"), lib_y=y[D].astype(str), t_margin=tg, min_bands=MIN_BANDS, deriv=DERIV, win=WIN,
                  lib_A=X[D].astype("f4"), lib_id=m.sample_id[D].tolist())
    # --- rubber reference screen (unvalidated suggestions; see spectraiq/rubber.py). Optional: skipped if download fails.
    rubber_rep = None
    try:
        sr = np.flatnonzero(m.sample_id == "FLOPP-e_SR_1")
        b, rubber_rep = rubber.build(F[D], DERIV, WIN, ROOT / ".cache" / "openspecy", [("FLOPP-e_SR_1 (other lab)", X[i], "Silicone rubber") for i in sr])
        bundle.update({k: v for k, v in b.items() if k.startswith("rub_")})
        print("rubber screen:", json.dumps(rubber_rep))
    except Exception as e:
        print("rubber screen skipped:", e)
        old = json.loads((ROOT / "docs" / "results.json").read_text()).get("Rubber screen") if (ROOT / "docs" / "results.json").exists() else None
        if old: rubber_rep = {**old, "rebuilt_this_run": False}   # keep the last report, clearly marked as not rebuilt
    joblib.dump(bundle, out / "model.joblib", compress=3)
    # --- sealed tests
    rep = dict(train_n=int(len(D)), classes=sorted(set(y[D])), rule="margin + band check", cutoffs=dict(margin=tg, min_bands=MIN_BANDS),
               dev_cutoff_choice=dict(coverage=float(best[2]), accuracy_when_answered=float(best[3]), wrong_answers=best[4], unknowns_named=float(best[5])),
               note="Re-scored with the margin rule on 2026-12-22. The sealed tests had already been seen: this is not a new accuracy claim."); rows = []
    for name, k in {"New lab (Jung 2018)": m.study == "jung", "Weathered particles (FLOPP-e)": m.env}.items():
        i = np.flatnonzero(k.to_numpy() & known & np.isin(y, model.classes_)); lab, p, c, g = score(model, F[D], y[D], F[i]); ok = lab == y[i]; s = (g >= tg) & bands_ok(X[i], lab)
        C = F[i] @ F[D].T; lm = y[D][C.argmax(1)] == y[i]
        rep[name] = dict(n=len(i), accuracy=ok.mean(), balanced=bal(y[i].astype(str), lab.astype(str)), library_match=lm.mean(), answered=s.mean(), accuracy_when_answered=ok[s].mean())
        for t in np.unique(y[i]): q = y[i] == t; rows.append((name, t, q.sum(), ok[q].sum(), s[q].sum(), (ok & s)[q].sum()))
        for j in np.flatnonzero(~ok): print("  miss", m.sample_id[i[j]], y[i[j]], "->", lab[j], round(g[j], 2), round(c[j], 2), "ANSWERED" if s[j] else "not sure")
    i = np.flatnonzero(~dev & ~known); lab, p, c, g = score(model, F[D], y[D], F[i]); s = (g >= tg) & bands_ok(X[i], lab) & (lab != OTHER)
    rep["Materials it was never taught"] = dict(n=len(i), correctly_not_sure=1 - s.mean())
    print(pd.DataFrame(dict(t=m.type[i], lab=lab, s=s)).groupby(["t", "lab"]).s.agg(["size", "sum"]))
    # --- fair fight: library matching allowed to stay silent just as often
    cl = np.unique(y[D]); k = ~dev & known & np.isin(y, cl); fair = {}
    for name, q in {"New lab (Jung 2018)": (m.study == "jung").to_numpy(), "Weathered particles (FLOPP-e)": m.env.to_numpy()}.items():
        i = np.flatnonzero(k & q); lab, p, c, g = score(model, F[D], y[D], F[i]); s = (g >= tg) & bands_ok(X[i], lab); n = int(s.sum())
        C = F[i] @ F[D].T / F.shape[1]; S = np.stack([C[:, y[D] == t].max(1) for t in cl], 1); so = np.sort(S, 1); bad = cl[S.argmax(1)] != y[i]
        fair[name] = dict(answered=n, spectraiq_wrong=int((lab != y[i])[s].sum()), library_wrong_match_cutoff=int(bad[np.argsort(-so[:, -1])[:n]].sum()), library_wrong_margin_cutoff=int(bad[np.argsort(-(so[:, -1] - so[:, -2]))[:n]].sum()))
    rep["equal_coverage"] = fair
    # --- what a naive random split would have claimed
    A = np.flatnonzero(known); a, b = train_test_split(A, test_size=.2, random_state=0, stratify=None); rep["naive_random_split_accuracy"] = (mk().fit(F[a], y[a]).predict(F[b]) == y[b]).mean()
    if rubber_rep: rep["Rubber screen"] = rubber_rep
    rep = json.loads(json.dumps(rep, default=float)); json.dump(rep, open(ROOT / "docs" / "results.json", "w"), indent=1)
    t = pd.DataFrame(rows, columns=["test", "material", "n", "correct", "answered", "answered_correct"]); t.to_csv(ROOT / "docs" / "results_by_material.csv", index=False)
    print(json.dumps(rep, indent=1)); print(t.to_string())
    samples(out)

def samples(out):
    """A few held-out spectra as example files."""
    d = pd.read_csv(find() / "frond_2021.csv.xz").set_index("sample_id"); (out / "samples").mkdir(exist_ok=True)
    c = sorted((k for k in d.columns if k.replace(".", "", 1).isdigit() and float(k) >= 676), key=float)
    for i, n in {"FLOPP-e_PET_1": "PET", "FLOPP-e_PA_1": "Nylon", "FLOPP-e_EVA_2": "EVA", "FLOPP-e_PE_49": "Weathered PE (hard)", "FLOPP-e_SR_1": "Silicone rubber (rubber screen)"}.items():
        pd.DataFrame({"wavenumber": c, "transmittance": d.loc[i, c].to_numpy()}).to_csv(out / "samples" / f"{n}.csv", index=False)

if __name__ == "__main__": build()
