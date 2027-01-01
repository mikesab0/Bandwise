import joblib, numpy as np, pytest
from pathlib import Path
from bandwise.core import *
import json
from bandwise.data import ROOT
B = joblib.load(ROOT / "build" / "model.joblib")
def go(n):
    x, y, k = read_file(n + ".csv", (ROOT / "build" / "samples" / f"{n}.csv").read_bytes()); return x, y, k
@pytest.mark.parametrize("n,l", [("PET", "PET"), ("Nylon", "Nylon (PA)"), ("EVA", "EVA")])
def test_known(n, l): assert identify(to_grid(*go(n)), B)["label"] == l
def test_never_taught_is_not_sure(): assert not identify(to_grid(*go("Silicone rubber (not in main model)")), B)["sure"]
def test_absorbance_and_transmittance_agree():
    x, y, _ = go("PET"); a = to_grid(x, -np.log10(np.clip(y, .5, None) / 100)); assert identify(a, B)["label"] == "PET"
def test_order_does_not_matter():
    x, y, _ = go("PET"); assert np.allclose(to_grid(x[::-1], y[::-1]), to_grid(x, y))
def test_jcamp():
    x, y, _ = go("PET"); g = np.linspace(x[0], x[-1], 1700); v = np.interp(g, x, y)
    s = f"##FIRSTX={g[0]}\n##LASTX={g[-1]}\n##YUNITS=TRANSMITTANCE\n##YFACTOR=1\n##XYDATA=(X++(Y..Y))\n" + "\n".join(f"{g[i]:.2f} " + " ".join(f"{t:.4f}" for t in v[i:i+10]) for i in range(0, 1700, 10)) + "\n##END="
    assert identify(to_grid(*read_file("a.jdx", s)), B)["label"] == "PET"
def test_short_range_rejected():
    with pytest.raises(ValueError): to_grid(np.linspace(1000, 2000, 500), np.random.rand(500))
def test_noise_is_not_sure(): assert not identify(np.random.default_rng(0).normal(size=len(GRID)), B)["sure"]
def test_accuracy_has_not_dropped():
    r = json.loads((ROOT / "docs" / "results.json").read_text())
    assert r["New lab (Jung 2018)"]["accuracy_when_answered"] >= .985
    assert r["Weathered particles (FLOPP-e)"]["accuracy_when_answered"] >= .96
    assert r["New lab (Jung 2018)"]["answered"] >= .80

def _make_spa(x, y):
    """Minimal OMNIC .spa in the layout real files use: directory at byte 304, block 2 header, block 3 float32 data."""
    import struct
    head = bytearray(b"Spectral Data File\r\n".ljust(304, b"\0"))
    hdr = bytearray(64); struct.pack_into("<I", hdr, 4, len(y)); struct.pack_into("<ff", hdr, 16, x.max(), x.min())
    dat = np.asarray(y, "<f4").tobytes(); h_off = 304 + 16 * 3; d_off = h_off + len(hdr)
    dir_ = struct.pack("<HII6x", 2, h_off, len(hdr)) + struct.pack("<HII6x", 3, d_off, len(dat)) + bytes(16)
    return bytes(head + dir_ + hdr + dat)
def test_spa_matches_csv():
    x, y, _ = go("PET"); g = np.linspace(x.max(), x.min(), 1800); v = np.interp(g, x[::-1] if x[0] > x[-1] else x, y[::-1] if x[0] > x[-1] else y)
    xs, ys, _ = read_file("a.spa", _make_spa(g, v)); assert np.allclose(xs, g, atol=1e-3) and np.allclose(ys, v, atol=1e-4)
    assert identify(to_grid(xs, ys), B)["label"] == "PET"
def test_spa_rejects_other_files():
    with pytest.raises(ValueError): read_file("a.spa", b"not a spectrum" * 50)
@pytest.mark.skipif("rub_F" not in B, reason="rubber screen not built")
def test_rubber_screen():
    from bandwise.rubber import screen
    assert screen(to_grid(*go("Silicone rubber (not in main model)")), B)["label"] == "Silicone rubber"
    assert not screen(to_grid(*go("PET")), B)["passed"]

def test_filler_screen():
    """Synthetic calcite bands on a PE-like spectrum are flagged; PE's own 719 rock alone is not."""
    from bandwise.fillers import screen
    g = lambda w, s, h=1.0: h * np.exp(-0.5 * ((GRID - w) / s) ** 2)
    pe = g(2915, 10) + .8 * g(2848, 8) + .4 * g(1465, 6) + .3 * g(719, 4)
    assert screen(pe, "PE") == []
    filled = pe + .4 * g(1420, 25) + .3 * g(875, 4) + .2 * g(712, 3)
    assert [f["filler"] for f in screen(filled, "PE")] == ["Calcium carbonate"]
    # PET's own 872 aromatic band must not count as carbonate nu2
    pet = g(1715, 8) + g(1242, 10) + .5 * g(872, 4) + .3 * g(1420, 20) + .3 * g(712, 3)
    assert screen(pet, "PET") == []
