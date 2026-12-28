"""Dev-only count of overlapping band labels on the spectrum chart, before and after `chart.band_labels`.
Run: python -m experiments.band_label_overlap   (never loads split == "test")."""
import numpy as np
from collections import Counter
from bandwise.core import BANDS, explain
from bandwise.chart import band_labels
from bandwise.data import load

GAP = 40  # cm⁻¹ closer than this ≈ rotated labels touch on a ~800 px chart

def clashes(xs):
    xs = sorted(xs); return sum(b - a < GAP for a, b in zip(xs, xs[1:]))

X, m = load(); dev = (m.split != "test").to_numpy()
before, after, rows, by_class = Counter(), Counter(), Counter(), Counter()
for A, lab in zip(X[dev], m.label.to_numpy()[dev]):
    if lab not in BANDS: continue
    ev = explain(A, lab)
    b = clashes([at if hit else bb for bb, _, hit, at in ev]); before[b > 0] += 1; by_class[lab, b > 0] += 1
    L = band_labels(ev, gap=GAP)
    a = sum(clashes([l["x"] for l in L if l["row"] == r]) for r in {l["row"] for l in L}); after[a > 0] += 1
    rows[max(l["row"] for l in L) + 1 if L else 0] += 1
n = sum(before.values())
print(f"dev spectra with a band list: {n}")
print(f"charts with overlapping labels: before {before[True]} ({before[True]/n:.1%}), after {after[True]}")
print("label rows needed:", dict(sorted(rows.items())))
print("before, per class:", {c: f"{by_class[c, True]}/{by_class[c, True] + by_class[c, False]}" for c in sorted({k[0] for k in by_class})})
