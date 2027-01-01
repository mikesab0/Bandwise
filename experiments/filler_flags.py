"""E9: filler screen (calcium carbonate, talc, silica) on DEV data only. The sealed tests are never loaded into a metric.

No open dataset labels fillers, so sensitivity cannot be measured. What this measures:
- flag rate per dev class and lab, with and without the "claimed band" rule (a filler band next to one of the
  polymer's own bands does not count). Every flag on a supposedly unfilled class is an upper bound on false flags.
- a positive control: Frond "Rubber (filled)", whose BANDS entry already lists a silica filler band.
Run: python experiments/filler_flags.py   -> prints tables used in docs/findings/filler_flags.md
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from bandwise.data import load
from bandwise.fillers import screen, FILLER_BANDS

X, m = load(); dev = (m.split == "dev").to_numpy()
assert not (m.split[dev] == "test").any()
X, m = X[dev], m[dev].reset_index(drop=True)
lab = m.label.fillna("(unlabeled " + m.type + ")")
RULES = ["naive", "all_unclaimed", "roles"]
rows = []
for i in range(len(m)):
    l = m.label[i] if pd.notna(m.label[i]) else None
    got = {r: {f["filler"] for f in screen(X[i], l, rule=r, fillers=FILLER_BANDS)} for r in RULES}
    for f in FILLER_BANDS:
        rows.append(dict(idx=i, study=m.study[i], label=lab[i], type=m.type[i], id=m.sample_id[i], filler=f, **{r: f in got[r] for r in RULES}))
R = pd.DataFrame(rows)
print("n dev spectra:", len(m))
for f in FILLER_BANDS:
    g = R[R.filler == f]
    t = g.groupby(["study", "label"])[RULES].sum().assign(n=g.groupby(["study", "label"]).size())
    print(f"\n== {f}: flagged " + ", ".join(f"{r} {int(g[r].sum())}" for r in RULES))
    print(t[t[RULES].sum(axis=1) > 0].to_string())
print("\n== any ENABLED filler flagged (shipped 'roles' rule), rate per lab")
from bandwise.fillers import ENABLED
e = R[R.filler.isin(ENABLED)].groupby(["study", "idx"])[RULES].any().groupby("study").mean().round(3); print(e.to_string())
print("\n== spectra flagged by an enabled filler, 'roles' rule")
print(R[R.roles & R.filler.isin(ENABLED)][["study", "label", "type", "id", "filler"]].to_string())
