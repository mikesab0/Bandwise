"""Rubber reference screen.

Too few usable open rubber spectra exist to train and validate rubber classes (see docs/DATA_LICENSES.md), so rubbers
are handled by a reference screen, not the classifier: the spectrum is compared with a small set of rubber reference
spectra and checked for cited bands. The app shows the result as an unvalidated suggestion, never as an identification.

Spectra come from the Open Specy library (pinned version). Only IDs and labels live in this repo (rubber_refs.csv);
the spectra are downloaded at build time and never committed.
  reference : Primpke et al. 2018 ATR spectra (CC BY 4.0), 1-2 per rubber
  excluded  : Cowger et al. 2024 plate-reader rubber spectra; on inspection they carry no usable signal or their bands
              contradict the label (e.g. "silicone" without Si-O-Si). Listed for transparency, never used.
"""
import subprocess, sys, warnings
import numpy as np, pandas as pd
from pathlib import Path
from .core import to_grid, features

HERE = Path(__file__).resolve().parent
REFS = HERE / "rubber_refs.csv"
LIB_URL = "https://d2jrxerjcsjhs7.cloudfront.net/raw.rds?versionId=LMOcxnkXhqXG_vVdXLY33smJXI9jtMK1"   # 2026-10-21 upload


def fetch(cache):
    """Returns (A on GRID, refs table). Downloads ~240 MB once, keeps only the selected spectra, deletes the rest."""
    cache = Path(cache); cache.mkdir(parents=True, exist_ok=True); out = cache / "rubber.npz"
    refs = pd.read_csv(REFS)
    if not out.exists():
        raw = cache / "openspecy_raw.rds"
        if not raw.exists():
            subprocess.run(["curl", "-sSfL", "-o", str(raw), LIB_URL], check=True)
        import rdata
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            f = rdata.read_rds(raw, default_encoding="utf-8")["ftir"]
        w = np.asarray(f["wavenumber"], float); X = np.asarray(f["spectra"].values, float)
        if X.shape[0] == len(w): X = X.T
        md = f["metadata"]; md.columns = [str(c) for c in md.columns]
        key = md["organization"].astype(str) + "|" + md["sample_name"].astype(str)
        pos = {k: i for i, k in enumerate(key)}
        idx = [pos.get(f"{o}|{s}") for o, s in zip(refs.organization, refs.sample_name)]
        found = np.array([i is not None for i in idx])
        if not found.all(): print(f"rubber screen: {(~found).sum()} reference spectra missing from the library", file=sys.stderr)
        A = np.array([to_grid(w, X[i], "absorbance") for i in idx if i is not None])
        np.savez_compressed(out, A=A.astype("f4"), sample_name=refs.sample_name[found].to_numpy(str))
        del f, X; raw.unlink()
    z = np.load(out)
    refs = refs.set_index("sample_name").loc[z["sample_name"]].reset_index()
    return z["A"].astype(float), refs


def screen(A, b):
    """Best rubber reference match for one spectrum. Returns None if the bundle has no rubber screen."""
    if "rub_F" not in b: return None
    q = features(A, b["deriv"], b["win"])[0]
    c = b["rub_F"] @ q / len(q)
    labels = np.unique(b["rub_y"])
    best = {l: float(c[b["rub_y"] == l].max()) for l in labels}
    order = sorted(best, key=best.get, reverse=True)
    top = order[0]; margin = best[top] - (best[order[1]] if len(order) > 1 else 0)
    j = np.flatnonzero(b["rub_y"] == top)[c[b["rub_y"] == top].argmax()]
    return dict(label=top, match=best[top], margin=margin, passed=best[top] >= b["rub_t"], ref_index=int(j),
                scores=[(l, best[l]) for l in order])


def build(F_dev, deriv, win, cache, checks=()):
    """Fit the screen. The cutoff comes only from the main dev library (non-rubber): high enough that at most 1% of
    those spectra would get a rubber suggestion. `checks` are (name, A, true_label) spectra from other labs, scored once.
    """
    A, refs = fetch(cache)
    R = (refs.role == "reference").to_numpy(); A, refs = A[R], refs[R].reset_index(drop=True)
    F = features(A, deriv, win); y = refs.label.to_numpy(str)
    neg = (F_dev @ F.T / F.shape[1]).max(1)
    t = float(np.quantile(neg, .99))
    b = dict(rub_F=F.astype("f4"), rub_y=y, rub_A=A.astype("f4"), rub_t=t, deriv=deriv, win=win,
             rub_src=(refs.source + ": " + refs.identity).tolist())
    rows = []
    for name, a, lab in checks:
        s = screen(a, b)
        rows.append(dict(spectrum=name, true_label=lab, suggested=s["label"], match=round(s["match"], 3), passed=bool(s["passed"])))
    rep = dict(references=len(y), reference_counts=refs.label.value_counts().to_dict(), cutoff=round(t, 3),
               dev_nonrubber_flagged=round(float((neg >= t).mean()), 4), checks=rows,
               validated=False, note="1-2 references per rubber and no independent rubber test set: suggestions are unvalidated.")
    return b, rep
