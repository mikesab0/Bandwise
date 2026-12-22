"""SpectraIQ core: reading, cleaning, identifying and explaining FTIR spectra."""
import io, re
import numpy as np
from scipy.signal import find_peaks, savgol_filter

GRID = np.arange(680, 3601, 4.0)
# Ignore regions dominated by CO2 and diamond-ATR noise; keep the nitrile band near 2240.
KEEP = ~(((GRID > 1850) & (GRID < 2200)) | ((GRID > 2280) & (GRID < 2700)))

# Characteristic bands (cm-1) from standard polymer FTIR references. Used to EXPLAIN a
# result, never to make the prediction.
BANDS = {
 "PE": {2915:"CH2 asym. stretch",2848:"CH2 sym. stretch",1465:"CH2 bend",719:"CH2 rock"},
 "PP": {2950:"CH3 stretch",2917:"CH2 stretch",1455:"CH2/CH3 bend",1376:"CH3 umbrella",1167:"C-C / CH3 rock",997:"isotactic PP band",973:"isotactic PP band",841:"isotactic PP band"},
 "PS": {3025:"aromatic C-H",2920:"CH2 stretch",1601:"aromatic ring",1492:"aromatic ring",1452:"CH2 / ring",756:"ring C-H out-of-plane",698:"ring out-of-plane"},
 "PET": {1715:"ester C=O",1242:"C-O stretch",1095:"C-O stretch",1017:"aromatic in-plane C-H",872:"aromatic C-H",724:"aromatic / ester bend"},
 "PVC": {1427:"CH2 bend",1331:"C-H bend",1254:"CHCl bend",1097:"C-C stretch",964:"CH2 rock"},
 "Nylon (PA)": {3298:"N-H stretch",2932:"CH2 stretch",2859:"CH2 stretch",1636:"amide I",1539:"amide II"},
 "EVA": {2916:"CH2 stretch",2849:"CH2 stretch",1738:"acetate C=O",1465:"CH2 bend",1371:"acetate CH3",1239:"acetate C-O",1020:"C-O",720:"CH2 rock"},
 "Polyurethane": {3325:"N-H stretch",1725:"urethane C=O",1700:"H-bonded C=O",1530:"amide II",1222:"C-O / C-N",1078:"C-O-C"},
 "ABS": {2922:"CH2 stretch",2237:"nitrile C≡N",1602:"aromatic ring",1494:"aromatic ring",1452:"CH2 bend",966:"trans butadiene",759:"ring C-H",699:"ring"},
 "Polycarbonate": {1770:"carbonate C=O",1503:"aromatic ring",1364:"C(CH3)2",1218:"C-O-C",1186:"C-O-C",1158:"C-O-C",1013:"O-C-O",828:"para ring C-H"},
 "PLA": {1748:"ester C=O",1452:"CH3 bend",1381:"C-H bend",1180:"C-O-C",1127:"CH3 rock",1080:"C-O",1043:"C-CH3"},
 "Cellulose": {3335:"O-H stretch",2900:"C-H stretch",1427:"CH2 bend",1160:"C-O-C bridge",1105:"ring",1054:"C-O",1030:"C-O"},
 "Cellulose acetate": {1737:"acetate C=O",1368:"CH3 bend",1220:"acetate C-O",1032:"C-O-C",902:"ring"},
 "Acrylic": {2242:"nitrile C≡N",1732:"ester C=O",1452:"CH2 bend",1230:"C-O"},
 "Rubber (filled)": {2917:"CH2 stretch",2849:"CH2 stretch",1450:"CH2 bend",1375:"CH3 bend",1085:"silica filler Si-O"},
 # Rubber reference screen (spectraiq/rubber.py). PENDING REVIEW by Michael (CLAUDE.md rule 7); sources in BAND_SOURCES.
 "Silicone rubber": {2962:"CH3 asym. stretch",1258:"Si-CH3 sym. deformation",1080:"Si-O-Si asym. stretch",1010:"Si-O-Si asym. stretch",790:"Si-C stretch / CH3 rock"},
 "Nitrile rubber (NBR)": {2920:"CH2 asym. stretch",2850:"CH2 sym. stretch",2237:"nitrile C≡N stretch",1440:"CH2 bend",966:"trans-1,4-butadiene =C-H wag",911:"1,2-vinyl =CH2 wag"},
 "SBR": {3025:"aromatic C-H stretch",2918:"CH2 stretch",1601:"aromatic ring",1493:"aromatic ring",966:"trans-1,4-butadiene =C-H wag",911:"1,2-vinyl =CH2 wag",699:"monosubstituted ring out-of-plane"},
 "EPDM": {2920:"CH2 asym. stretch",2851:"CH2 sym. stretch",1462:"CH2 bend",1376:"CH3 umbrella (propylene)",722:"CH2 rock (ethylene runs)"},
 "Neoprene (CR)": {2920:"CH2 stretch",1660:"C=C stretch (chlorinated)",1430:"CH2 bend",1115:"C-C stretch",825:"=C-H out-of-plane"},
 "Styrene-isoprene (SIS)": {3025:"aromatic C-H stretch",2925:"CH2 stretch",1601:"aromatic ring",1493:"aromatic ring",1376:"isoprene CH3 bend",835:"cis-1,4-isoprene =C-H out-of-plane",699:"ring out-of-plane"},
}
PENDING_REVIEW = {"Silicone rubber", "Nitrile rubber (NBR)", "SBR", "EPDM", "Neoprene (CR)", "Styrene-isoprene (SIS)"}
BAND_SOURCES = ("Socrates G. (2001) Infrared and Raman Characteristic Group Frequencies, 3rd ed., Wiley; "
                "Launer P.J., Arkles B. (2013) Infrared Analysis of Organosilicon Compounds, in Silicon Compounds: Silanes & Silicones, Gelest; "
                "Primpke et al. (2018) Anal. Bioanal. Chem. 410:5131, doi:10.1007/s00216-018-1156-x (reference spectra).")

def is_transmittance(y):
    """Peaks point down in %T: the typical value then sits near the top of the range."""
    lo, med, hi = np.percentile(y, [0.5, 50, 99.5])
    return (med - lo) > (hi - med)

def to_grid(x, y, kind="auto"):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y); x, y = x[ok], y[ok]
    if len(x) < 100: raise ValueError("Too few data points; is this a full spectrum?")
    o = np.argsort(x); x, y = x[o], y[o]
    if x[0] > 760 or x[-1] < 3050:
        raise ValueError(f"Spectrum covers {x[0]:.0f}-{x[-1]:.0f} cm-1; need about 700-3100 at least.")
    if kind == "transmittance" or (kind == "auto" and is_transmittance(y[(x > 680) & (x < 3600)])):
        if np.percentile(y, 99) < 2.5: y = y * 100        # fractional transmittance
        y = -np.log10(np.clip(y, 0.5, None) / 100)
    return np.interp(GRID, x, y)

def clean(A):
    """Absorbance scaled 0-1 on the common grid, for display and peak picking."""
    A = A - np.percentile(A, 2)
    return A / max(A[KEEP].max(), 1e-9)

def features(A, deriv=1, win=9):
    """Derivative (removes baseline) then unit variance (removes thickness/contact)."""
    A = np.atleast_2d(A)
    F = savgol_filter(A, win, 2, deriv=deriv, axis=1)[:, KEEP]
    F = F - F.mean(1, keepdims=True)
    return F / (F.std(1, keepdims=True) + 1e-12)

def peaks(A, prominence=0.03):
    c = clean(A); i, _ = find_peaks(c, prominence=prominence)
    i = i[KEEP[i]]
    return GRID[i], c[i]

def explain(A, label, tol=12):
    """Which expected bands for `label` are present in this spectrum?"""
    px, _ = peaks(A, 0.015); rows = []
    for b, why in BANDS.get(label, {}).items():
        d = np.abs(px - b)
        hit = len(px) > 0 and d.min() <= tol
        rows.append((b, why, bool(hit), float(px[d.argmin()]) if hit else None))
    return rows

MIN_BANDS = 0.7   # share of a class's expected bands that must be found (experiments/RESULTS.md, E1 and E6)

def band_fraction(A, label):
    """Share of `label`'s expected bands found in A, or None if the class has no band list."""
    ev = explain(A, label)
    return float(np.mean([e[2] for e in ev])) if ev else None

def identify(A, bundle, top=3):
    """Answer only when the top1-top2 model-score margin clears the dev-chosen cutoff and, for classes
    with a band list, at least MIN_BANDS of the expected bands are present. Library match is always reported."""
    F = features(A, bundle["deriv"], bundle["win"])
    p = bundle["model"].predict_proba(F)[0]; cls = bundle["model"].classes_
    corr = (F @ bundle["lib_F"].T)[0] / F.shape[1]
    o = np.argsort(p)[::-1]
    cands = [dict(label=str(cls[i]), prob=float(p[i]),
                  match=float(corr[bundle["lib_y"] == cls[i]].max())) for i in o[:top]]
    best = cands[0]
    margin = float(p[o[0]] - p[o[1]]) if len(o) > 1 else float(p[o[0]])
    bands = band_fraction(A, best["label"])
    margin_ok = margin >= bundle["t_margin"]
    bands_ok = bands is None or bands >= bundle.get("min_bands", MIN_BANDS)
    sure = margin_ok and bands_ok
    return dict(label=best["label"] if sure else "Not sure", sure=bool(sure), candidates=cands,
                margin=margin, margin_ok=bool(margin_ok), bands_found=bands, bands_ok=bool(bands_ok))

def read_file(name, raw):
    """Two-column CSV/TXT, simple JCAMP-DX or Thermo OMNIC .spa. Returns x, y, kind."""
    if re.search(r"\.spa$", name, re.I): return _spa(raw)
    text = raw.decode("utf-8", "ignore") if isinstance(raw, bytes) else raw
    if re.search(r"\.(jdx|dx|jcamp)$", name, re.I): return _jcamp(text)
    rows = []
    for ln in text.splitlines():
        v = re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", ln)
        if len(v) >= 2 and not re.search(r"[A-DF-Za-df-z]", ln): rows.append((float(v[0]), float(v[1])))
    if not rows: raise ValueError("No numeric wavenumber/intensity columns found.")
    a = np.array(rows); return a[:, 0], a[:, 1], "auto"

def _spa(raw):
    """Thermo OMNIC .spa: a 16-byte-per-entry directory at byte 304. Block 2 = axis header, block 3 = float32 data."""
    import struct
    if not isinstance(raw, (bytes, bytearray)) or len(raw) < 320 or not raw.startswith(b"Spectral Data File"):
        raise ValueError("Not a Thermo OMNIC .spa file.")
    blocks = {}
    for pos in range(304, min(len(raw), 304 + 16 * 64), 16):
        key, off, size = struct.unpack_from("<HII", raw, pos)
        if key == 0 and off == 0: break
        blocks.setdefault(key, (off, size))
    if 2 not in blocks or 3 not in blocks: raise ValueError("This .spa file has no spectrum block.")
    h = blocks[2][0]; n = struct.unpack_from("<I", raw, h + 4)[0]
    hi, lo = struct.unpack_from("<ff", raw, h + 16)
    off, size = blocks[3]; n = min(n, size // 4)
    y = np.frombuffer(raw, "<f4", n, off).astype(float)
    if not (100 < lo < hi < 20000) or n < 100: raise ValueError("Couldn't read the wavenumber axis in this .spa file.")
    return np.linspace(hi, lo, n), y, "auto"

def _jcamp(text):
    h = {m[0].strip().upper(): m[1].strip() for m in re.findall(r"##([^=]+)=([^\n]*)", text)}
    if "MICRO" in h.get("XUNITS", "").upper(): raise ValueError("This file is in micrometers, not cm-1.")
    body = re.search(r"##XYDATA=[^\n]*\n(.*?)##", text + "\n##", re.S)
    if not body: raise ValueError("Only JCAMP files with an XYDATA block are supported.")
    if re.search(r"[A-DF-Za-df-z@%]", body[1]): raise ValueError("Compressed JCAMP is not supported; export as CSV.")
    ys = []
    for ln in body[1].splitlines():
        v = re.findall(r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?", ln); ys += [float(t) for t in v[1:]]
    y = np.array(ys) * float(h.get("YFACTOR", 1))
    x = np.linspace(float(h["FIRSTX"]), float(h["LASTX"]), len(y))
    u = h.get("YUNITS", "").upper()
    return x, y, "transmittance" if "TRANS" in u else "absorbance" if "ABS" in u else "auto"
