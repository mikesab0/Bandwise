"""Fetches open FTIR data (carried by the `xpectrass` PyPI package) and cleans the labels."""
import subprocess, sys, tempfile, zipfile
import numpy as np, pandas as pd
from pathlib import Path
from .core import to_grid, clean, GRID
NAME = {"HDPE":"PE","LDPE":"PE","PE":"PE","PEF":"PE","PP":"PP","PS":"PS","PET":"PET","PVC":"PVC","PA":"Nylon (PA)",
 "PEVA":"EVA","PU":"Polyurethane","ABS":"ABS","PC":"Polycarbonate","PLA":"PLA","CE":"Cellulose","CO":"Cellulose",
 "CA":"Cellulose acetate","AC":"Acrylic"}
# Subtype, kept beside the family label. Only from the source's own label; empty when the source does not say.
# Jung 2018 and Villegas-Camacho 2024 name HDPE/LDPE. Not used by the model yet (see docs/NIGHTLY_QUEUE.md).
SUBTYPE = {"HDPE":"HDPE", "LDPE":"LDPE"}
BLEND, OTHER = "PE/PP blend", "Other material"
def _h(c, w, tol=8): return c[np.abs(GRID - w) <= tol].max()
def passes_chemistry(label, A):
    """Bands a labelled spectrum must show. Catches wrong labels in published TRAINING data; never applied to tests."""
    c = clean(A); base = lambda w: min(np.interp([w - 28, w + 28], GRID, c))
    bump = lambda w: _h(c, w) - max(base(w), 0)
    if label == "PE":  return _h(c, 2915) > .6 and _h(c, 2848) > .4
    if label == "EVA": return _h(c, 2916) > .6 and bump(1738) > .1 and bump(1239) > .1
    if label == "PP":  return _h(c, 2950) > .4 and bump(1376) > .15
    if label == "PS":  return _h(c, 700) > .4 and _h(c, 1376) < .4
    if label == "PVC": return bump(1427) > .08 and bump(1254) > .08 and _h(c, 700, 6) < .98
    return True
ROOT = Path(__file__).resolve().parent.parent
def fetch_url(url, timeout=300):
    """HTTPS download that also works on macOS python.org builds, which ship without CA certificates."""
    import ssl, urllib.request
    try:
        import certifi; ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Bandwise (+https://github.com/mikesab0/Bandwise)"})
    return urllib.request.urlopen(req, timeout=timeout, context=ctx).read()
def find():
    """Data folder. Downloads once from PyPI and unpacks only the spectra; nothing is installed."""
    d = ROOT / ".cache" / "ftir"
    if not (d / "frond_2021.csv.xz").exists():
        import io, json, urllib.request
        meta = json.loads(fetch_url("https://pypi.org/pypi/xpectrass/0.0.4/json", 60))
        whl = next(u for u in meta["urls"] if u["filename"].endswith(".whl"))
        raw = fetch_url(whl["url"])
        import hashlib
        if hashlib.sha256(raw).hexdigest() != whl["digests"]["sha256"]: raise RuntimeError("xpectrass download failed its checksum")
        d.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for n in z.namelist():
                if n.endswith(".csv.xz"): (d / Path(n).name).write_bytes(z.read(n))
    return d
def load(root=None, with_audit=False):
    root = Path(root) if root else find(); X, M = [], []
    for f, kind in [("frond_2021","transmittance"),("kedzierski_2019","absorbance"),("jung_2018","transmittance"),("villegas_camacho_2024_c4","transmittance")]:
        d = pd.read_csv(root / f"{f}.csv.xz")
        num = [c for c in d.columns if c.replace(".", "", 1).isdigit()]
        w = np.array([float(c) for c in num]); V = d[num].to_numpy(float)
        if f == "frond_2021": k = w >= 676; w, V = w[k], V[:, k]     # below this is zero padding
        X.append(np.array([to_grid(w, v, kind) for v in V]))
        m = d[["sample_id", "type"]].copy(); m["study"] = f.split("_")[0]; M.append(m)
    X, m = np.vstack(X), pd.concat(M, ignore_index=True)
    m["label"] = m.type.map(NAME)
    m["subtype"] = m.type.map(SUBTYPE)
    m.loc[m.sample_id.str.contains("FLOPP-e_EVA"), "label"] = "EVA"                # filed as PVC; name and peaks say EVA
    m.loc[(m.study == "frond") & (m.type == "R"), "label"] = "Rubber (filled)"      # not the same material as Kedzierski "R"
    m.loc[(m.study == "kedzierski") & (m.type == "CE"), "label"] = None             # one broad band; not convincing cellulose
    k = m.study == "kedzierski"
    m.loc[k & (m.type == "R"), "label"] = BLEND       # shows PE (720, 1465) and PP (1376) bands together
    m.loc[k & m.type.isin(["M1", "M2", "U2", "PEL", "CE"]), "label"] = OTHER   # source authors' unresolved groups
    m.loc[m.label.isna(), "subtype"] = None                                       # a subtype never outlives its family label
    m["env"] = m.sample_id.str.startswith("FLOPP-e")
    tr = (m.study.isin(["kedzierski", "villegas"]) & m.label.notna()).to_numpy()   # FLOPP was curated from known items
    good = np.array([not t or passes_chemistry(l, a) for t, l, a in zip(tr, m.label, X)])
    m["original_row"] = np.arange(len(m)); audit = m[~good].copy()
    r = np.random.default_rng(0); keep = good.copy()
    keep[pd.DataFrame(X.round(5)).duplicated().to_numpy()] = False
    for t in m.type[m.study == "villegas"].unique():                                # near-identical repeats: keep 60 per type
        i = np.flatnonzero((m.study == "villegas") & (m.type == t) & keep); keep[i] = False; keep[r.choice(i, min(60, len(i)), False)] = True
    X, m = X[keep], m[keep].reset_index(drop=True)
    # Sealed tests: Jung (a lab never trained on) and FLOPP-e (particles collected from the environment).
    m["split"] = np.where((m.study == "jung") | m.env, "test", "dev")
    return (X, m, audit) if with_audit else (X, m)
