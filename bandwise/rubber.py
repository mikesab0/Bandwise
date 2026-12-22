"""Rubber reference screen.

Too few usable open rubber spectra exist to train and validate rubber classes (see docs/DATA_LICENSES.md), so rubbers
are handled by a reference screen, not the classifier: the spectrum is compared with a small set of rubber reference
spectra and checked for cited bands. The app shows the result as an unvalidated suggestion, never as an identification.

Reference spectra are downloaded at build time from the original publication's supplementary file (Primpke et al.
2018, ESM 2, CC BY 4.0; ~9 MB) and never committed. Only IDs and labels live in this repo (rubber_refs.csv).
They are identical (cosine 1.000) to the copies in the Open Specy library, where they were first found.
  reference : Primpke et al. 2018 ATR spectra (CC BY 4.0), 1-2 per rubber
  excluded  : Cowger et al. 2024 plate-reader rubber spectra; on inspection they carry no usable signal or their bands
              contradict the label (e.g. "silicone" without Si-O-Si). Listed for transparency, never used.
"""
import io, sys
import numpy as np, pandas as pd
from pathlib import Path
from .core import to_grid, features

HERE = Path(__file__).resolve().parent
REFS = HERE / "rubber_refs.csv"
ESM_URL = ("https://static-content.springer.com/esm/art%3A10.1007%2Fs00216-018-1156-x/MediaObjects/"
           "216_2018_1156_MOESM2_ESM.xlsx")   # Primpke et al. 2018, Anal. Bioanal. Chem. 410:5131, CC BY 4.0


def fetch(cache):
    """Returns (A on GRID, refs table) for the reference rows. Downloads ~9 MB once and caches 9 spectra."""
    cache = Path(cache); cache.mkdir(parents=True, exist_ok=True); out = cache / "rubber_primpke.npz"
    refs = pd.read_csv(REFS); refs = refs[refs.role == "reference"].reset_index(drop=True)
    if not out.exists():
        import openpyxl
        from .data import fetch_url
        raw = fetch_url(ESM_URL, 120)
        ws = openpyxl.load_workbook(io.BytesIO(raw), read_only=True)["References"]
        it = ws.iter_rows(values_only=True); hdr = next(it)
        cols = [j for j, c in enumerate(hdr) if j > 0 and isinstance(c, (int, float))]
        w = np.array([hdr[j] for j in cols], float); want = set(refs.esm_id.astype(int)); S = {}
        for r in it:
            if isinstance(r[0], (int, float)) and int(r[0]) in want:
                S[int(r[0])] = np.array([r[j] if isinstance(r[j], (int, float)) else np.nan for j in cols], float)
        missing = want - set(S)
        if missing: print(f"rubber screen: reference IDs missing from the supplement: {sorted(missing)}", file=sys.stderr)
        keep = refs.esm_id.astype(int).isin(S)
        A = np.array([to_grid(w, S[int(i)], "absorbance") for i in refs.esm_id[keep]])
        np.savez_compressed(out, A=A.astype("f4"), esm_id=refs.esm_id[keep].to_numpy(int))
    z = np.load(out)
    refs = refs.set_index("esm_id").loc[z["esm_id"]].reset_index()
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
