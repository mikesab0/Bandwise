import json, joblib, numpy as np, pandas as pd, plotly.graph_objects as go, streamlit as st
from pathlib import Path
from bandwise.core import GRID, KEEP, BANDS, PENDING_REVIEW, BAND_SOURCES, clean, explain, features, identify, read_file, to_grid
from bandwise.rubber import screen
from bandwise.report import build_pdf
from bandwise.chart import band_labels

HERE = Path(__file__).parent
st.set_page_config(page_title="Bandwise · FTIR polymer ID", page_icon="🔬", layout="wide")

GREEN, AMBER, GRAY, BLUE, RED = "#15803d", "#b45309", "#9ca3af", "#2563eb", "#b91c1c"
ROW_PX = 30   # vertical step between staggered band-label rows
st.markdown("""<style>
.block-container {padding-top: 3.2rem; max-width: 1250px}
.siq-head h1 {font-size: 2rem; margin: 0}
.siq-head p {color: #6b7280; margin: .2rem 0 0}
.verdict {border-radius: .8rem; padding: 1.1rem 1.3rem; border: 1px solid; margin-bottom: .6rem}
.verdict.ok {background: #f0fdf4; border-color: #86efac}
.verdict.unsure {background: #fffbeb; border-color: #fcd34d}
.verdict .kicker {font-size: .78rem; font-weight: 600; letter-spacing: .06em; text-transform: uppercase}
.verdict.ok .kicker {color: #15803d} .verdict.unsure .kicker {color: #b45309}
.verdict .name {font-size: 2rem; font-weight: 700; color: #111827; line-height: 1.2; margin: .15rem 0 .35rem}
.verdict .why {color: #374151; font-size: .95rem}
.checks {display: flex; gap: .5rem; flex-wrap: wrap; margin-top: .7rem}
.chip {font-size: .82rem; padding: .25rem .6rem; border-radius: 999px; background: #fff; border: 1px solid #e5e7eb; color: #374151}
.chip b.pass {color: #15803d} .chip b.fail {color: #b91c1c}
.rubber {border-radius: .8rem; padding: .9rem 1.1rem; border: 1px dashed #f59e0b; background: #fffdf5; margin: .2rem 0 .8rem}
.rubber .t {font-weight: 600; color: #92400e} .rubber .s {color: #4b5563; font-size: .88rem; margin-top: .2rem}
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu {display: none !important}
.bw-head {display: flex; align-items: center; gap: .7rem}
.bw-head .word {font-size: 2.1rem; font-weight: 750; letter-spacing: -.02em; color: #0f172a; line-height: 1}
.bw-pill {font-size: .75rem; background: #ecfeff; color: #0f766e; border: 1px solid #99f6e4; border-radius: 999px; padding: .15rem .55rem; font-weight: 600}
.bw-sub {color: #475569; margin: .45rem 0 .9rem; font-size: 1.02rem}
.bw-stats {display: flex; gap: .7rem; flex-wrap: wrap; margin-bottom: .4rem}
.bw-stat {background: #fff; border: 1px solid #e2e8f0; border-radius: .7rem; padding: .55rem .85rem; min-width: 170px}
.bw-stat b {display: block; font-size: 1.35rem; color: #0f766e; line-height: 1.15}
.bw-stat span {font-size: .8rem; color: #64748b}
</style>""", unsafe_allow_html=True)

@st.cache_resource(show_spinner=False)
def bundle():
    if not (HERE / "build" / "model.joblib").exists() or not (HERE / "build" / "samples" / "PET.csv").exists():
        with st.spinner("First run: downloading open spectra and training. This takes a few minutes."):
            from bandwise.train import serve; serve()
    return joblib.load(HERE / "build" / "model.joblib")

@st.cache_data(show_spinner=False)
def results(): return json.loads((HERE / "docs" / "results.json").read_text())

B, R = bundle(), results()
TP, TM = B["t_prob"], B["t_match"]
SAMPLES = sorted((HERE / "build" / "samples").glob("*.csv"))

@st.cache_data
def tiers():
    """Validated = at least 15 spectra from labs never used in training, and at least 90% right when it answered."""
    t = pd.read_csv(HERE / "docs" / "results_by_material.csv").groupby("material")[["n", "answered", "answered_correct"]].sum()
    out = {}
    for c in R["classes"]:
        n, a, ok = (t.loc[c] if c in t.index else (0, 0, 0))
        out[c] = ("Validated", n, ok / a if a else None) if n >= 15 and a and ok / a >= .9 else ("Limited evidence", n, ok / a if a else None)
    for c in sorted(set(B.get("rub_y", []))): out[c] = ("Screened only", 0, None)
    return out
TIER = tiers()
TIER_STYLE = {"Validated": ("#15803d", "#f0fdf4", "✓"), "Limited evidence": ("#b45309", "#fffbeb", "◐"), "Screened only": ("#6b7280", "#f3f4f6", "○")}
def tier_chip(label):
    t = TIER.get(label)
    if not t: return ""
    col, bg, ic = TIER_STYLE[t[0]]
    return f'<span class="chip" style="color:{col};background:{bg};border-color:{col}33">{ic} {t[0]}</span>'

def analyze(name, raw, kind="auto"):
    x, y, k = read_file(name, raw); A = to_grid(x, y, k if kind == "auto" else kind)
    out = identify(A, B); c0 = out["candidates"][0]; rb = screen(A, B)
    # Rubber screen is shown only when the main model has no confident answer, or calls it rubber / other material.
    show_rb = bool(rb and rb["passed"] and (not out["sure"] or out["label"] in ("Rubber (filled)", "Other material")))
    i = np.flatnonzero(B["lib_y"] == c0["label"]); q = features(A, B["deriv"], B["win"])[0]
    ref = B["lib_A"][i[(B["lib_F"][i] @ q).argmax()]]
    r = dict(name=name, A=A, out=out, ev=explain(A, c0["label"]), ref=ref, ref_label=f"Closest {c0['label']} reference",
             rubber=rb if show_rb else None)
    if show_rb: r["rub_ev"] = explain(A, rb["label"]); r["rub_ref"] = B["rub_A"][rb["ref_index"]]
    return r

def status(r):
    if r["out"]["sure"]: return "Identified", r["out"]["label"]
    if r["rubber"]: return "Rubber suggestion", f"{r['rubber']['label']}?"
    return "Not sure", f"closest: {r['out']['candidates'][0]['label']}"

def spectrum_figure(r, show_ref, use_rubber=False):
    ev = r["rub_ev"] if use_rubber else r["ev"]
    d = np.where(KEEP, clean(r["A"]), np.nan)
    f = go.Figure(go.Scatter(x=GRID, y=d, name="Your spectrum", line=dict(width=1.8, color=BLUE), hovertemplate="%{x:.0f} cm⁻¹<extra></extra>"))
    if show_ref:
        ref, lab = (r["rub_ref"], f"{r['rubber']['label']} reference (Primpke 2018)") if use_rubber else (r["ref"], r["ref_label"])
        f.add_scatter(x=GRID, y=np.where(KEEP, clean(ref), np.nan) - 1.1, name=lab, line=dict(width=1.3, color=GRAY),
                      hovertemplate="%{x:.0f} cm⁻¹<extra>reference</extra>")
    gap = ~KEEP & (GRID >= 680) & (GRID <= 3600); edges = np.flatnonzero(np.diff(np.r_[0, gap.astype(int), 0]))
    for a, z in zip(edges[::2], edges[1::2] - 1):
        if z - a < 3: continue
        f.add_vrect(x0=GRID[a], x1=GRID[z], fillcolor="#f8fafc", opacity=1, line_width=0, layer="below")
        f.add_annotation(x=(GRID[a] + GRID[z]) / 2, y=0.02, yref="paper", text="skipped",
                         showarrow=False, font=dict(size=10, color="#94a3b8"))
    for b, why_b, hit, at in ev:
        xb = at if hit else b
        f.add_vrect(x0=xb - 6, x1=xb + 6, fillcolor=GREEN if hit else "#ef4444", opacity=.12 if hit else .07, line_width=0)
    labels = band_labels(ev); extra = ROW_PX * max((l["row"] for l in labels), default=0)
    for l in labels:   # close labels go on separate rows; same-peak labels merge (hover lists both bands)
        f.add_annotation(x=l["x"], y=1.04, yshift=ROW_PX * l["row"], text=l["text"], showarrow=False, textangle=-90, yanchor="bottom",
                         font=dict(size=10, color=GREEN if l["hit"] else RED), hovertext=l["hover"])
    f.update_layout(height=430 + extra, margin=dict(l=10, r=10, t=50 + extra, b=10), plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
                    hovermode="x unified", legend=dict(orientation="h", yref="container", y=1, yanchor="top", x=0),
                    xaxis=dict(title="Wavenumber (cm⁻¹)", gridcolor="#f1f5f9", range=[3600, 680]),
                    yaxis=dict(title="Absorbance (scaled)", showticklabels=False, gridcolor="#f1f5f9", zeroline=False))
    return f

def detail(r, key=""):
    out, ev = r["out"], r["ev"]; c0 = out["candidates"][0]; found = sum(e[2] for e in ev)
    p_ok, m_ok = c0["prob"] >= TP, c0["match"] >= TM
    if out["sure"]:
        cls, kicker, title = "ok", "Identified", out["label"]
        why = f"Both checks passed, and {found} of {len(ev)} expected {c0['label']} bands are present." if ev else "Both checks passed."
    else:
        cls, kicker = "unsure", "Not sure"
        title = f"Possibly {r['rubber']['label']}" if r["rubber"] else f"Closest is {c0['label']}"
        fails = ([] if p_ok else ["the model isn't confident enough"]) + ([] if m_ok else ["no reference spectrum matches closely"])
        why = "The evidence is too weak to call it: " + " and ".join(fails) + ". It may be a material Bandwise wasn't taught, a blend, or a degraded sample."
        if r["rubber"]: why = f"The main model's closest class is {c0['label']}, but the evidence is too weak. The rubber screen below suggests {r['rubber']['label']}."
    chip = lambda ok, label, v, t: f'<span class="chip"><b class="{"pass" if ok else "fail"}">{"✓" if ok else "✗"}</b> {label} {v:.2f} <span style="color:#9ca3af">(needs {t:.2f})</span></span>'
    st.markdown(f'<div class="verdict {cls}"><div class="kicker">{kicker}</div><div class="name">{title}</div>'
                f'<div class="why">{why}</div><div class="checks">{chip(p_ok, "Model score", c0["prob"], TP)}'
                f'{chip(m_ok, "Library match", c0["match"], TM)}'
                + (f'<span class="chip">{found} / {len(ev)} bands found</span>' if ev else "")
                + tier_chip(r["rubber"]["label"] if (r["rubber"] and not out["sure"]) else c0["label"]) + '</div></div>', unsafe_allow_html=True)
    rb = r["rubber"]
    if rb:
        rf = sum(e[2] for e in r["rub_ev"])
        st.markdown(f'<div class="rubber"><div class="t">🧪 Rubber screen: looks most like <b>{rb["label"]}</b> '
                    f'(match {rb["match"]:.2f}, {rf} of {len(r["rub_ev"])} bands)</div><div class="s">Unvalidated suggestion. '
                    f'Based on {len(B["rub_y"])} reference spectra (1–2 per rubber) from one lab; there is no independent rubber test set yet. '
                    'Confirm with a reference of your own.</div></div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1, 1])
    show_ref = c1.toggle("Overlay closest reference", value=True, key=f"ref{key}")
    use_rb = c2.toggle("Show rubber bands", value=False, key=f"rb{key}") if rb else False
    st.plotly_chart(spectrum_figure(r, show_ref, use_rb), width="stretch", config={"displaylogo": False}, key=f"fig{key}")
    st.caption("Green bands: expected peaks that were found. Red: expected but missing. Gray: regions skipped (CO₂ and diamond-ATR noise). Hover a label for the vibration.")
    a, b = st.columns([1, 1.4], gap="large")
    with a:
        st.markdown("**Top candidates**")
        C = out["candidates"][::-1]
        g = go.Figure(go.Bar(x=[c["prob"] for c in C], y=[c["label"] for c in C], orientation="h",
                             marker_color=[GREEN if (c is c0 and out["sure"]) else "#cbd5e1" for c in C],
                             text=[f"{c['prob']:.2f}  ·  library {c['match']:.2f}" for c in C], textposition="outside",
                             hovertemplate="%{y}: model %{x:.2f}<extra></extra>"))
        g.add_vline(x=TP, line=dict(color=AMBER, dash="dash", width=1), annotation_text="cutoff", annotation_font_size=10)
        g.update_layout(height=200, margin=dict(l=0, r=10, t=10, b=0), xaxis=dict(range=[0, 1.3], visible=False),
                        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(g, width="stretch", config={"displayModeBar": False}, key=f"bar{key}")
        st.caption("Scores rank the candidates. They are not probabilities of being right.")
    with b:
        tbl, lab = (r["rub_ev"], rb["label"]) if use_rb else (ev, c0["label"])
        if tbl:
            st.markdown(f"**Expected {lab} bands**" + (" · *assignments pending expert review*" if lab in PENDING_REVIEW else ""))
            st.dataframe(pd.DataFrame([{"": "✅" if h else "❌", "Expected (cm⁻¹)": bb, "Vibration": w, "Found at": f"{at:.0f}" if h else "—"}
                                       for bb, w, h, at in tbl]), hide_index=True, width="stretch")

def downloads(rs, stem):
    rows = []
    for r in rs:
        s, v = status(r)
        for n, c in enumerate(r["out"]["candidates"]):
            rows.append({"file": r["name"], "status": s, "result": v, "rank": n + 1, "material": c["label"],
                         "model_score": round(c["prob"], 3), "library_match": round(c["match"], 3),
                         "rubber_suggestion": r["rubber"]["label"] if r["rubber"] else ""})
    c1, c2, _ = st.columns([1, 1, 3])
    c1.download_button("⬇ CSV", pd.DataFrame(rows).to_csv(index=False), f"bandwise_{stem}.csv", "text/csv", width="stretch")
    c2.download_button("⬇ PDF report", build_pdf(rs, (TP, TM)), f"bandwise_{stem}.pdf", "application/pdf", width="stretch")

J, E = R["New lab (Jung 2018)"], R["Weathered particles (FLOPP-e)"]
st.markdown('<div class="bw-head"><svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="10" fill="#0f766e"/><polyline points="5,29 11,29 14,27 17,11 20,27 23,24 26,15 29,28 35,28" fill="none" stroke="#fff" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/></svg><span class="word">Bandwise</span><span class="bw-pill">Research preview</span></div>'
            '<p class="bw-sub">Identifies polymers from FTIR spectra, shows the peaks behind each answer, and says "not sure" instead of guessing.</p>'
            f'<div class="bw-stats"><div class="bw-stat"><b>{J["accuracy_when_answered"]:.1%}</b><span>right when it answers, {J["n"]} spectra from a lab it never trained on</span></div>'
            f'<div class="bw-stat"><b>{E["accuracy_when_answered"]:.1%}</b><span>right when it answers on weathered microplastics</span></div>'
            f'<div class="bw-stat"><b>Every answer</b><span>shows which expected peaks were found or missing</span></div></div>', unsafe_allow_html=True)
tab, acc, data, how = st.tabs(["Identify", "How accurate is it?", "Data & licenses", "How it works"])

# ---------------------------------------------------------------- Identify
with tab:
    left, right = st.columns([1, 2.4], gap="large")
    with left:
        with st.container(border=True):
            st.markdown("**Add spectra**")
            ups = st.file_uploader("Upload", type=["csv", "txt", "jdx", "dx", "spa"], accept_multiple_files=True, label_visibility="collapsed")
            names = [s.stem for s in SAMPLES]
            pick = st.selectbox("Or try a sample", names, index=names.index("PET") if "PET" in names else 0, disabled=bool(ups))
            with st.expander("Options and file formats"):
                kind = st.radio("Y-axis", ["auto", "absorbance", "transmittance"], horizontal=True)
                st.caption("Thermo OMNIC .spa, two-column CSV/TXT (wavenumber, intensity) or uncompressed JCAMP-DX. "
                           "Upload several files at once for a batch table and report. Needs roughly 700–3100 cm⁻¹; ATR spectra work best.")
        with st.container(border=True):
            st.markdown("**What it can identify**")
            for tier in TIER_STYLE:
                names = [k for k, v in TIER.items() if v[0] == tier]
                if not names: continue
                col, bg, ic = TIER_STYLE[tier]
                st.markdown(f'<div style="margin:.35rem 0 .1rem;font-size:.8rem;font-weight:600;color:{col}">{ic} {tier.upper()}</div>'
                            f'<div style="font-size:.85rem;color:#374151">{", ".join(names)}</div>', unsafe_allow_html=True)
            st.caption("Validated: 15+ spectra from labs never used in training, ≥90% right when it answered. "
                       "Limited: trained, too few independent test spectra to prove accuracy. Screened: unvalidated suggestions.")
    files = [(u.name, u.getvalue()) for u in ups] if ups else [(pick + ".csv", (HERE / "build" / "samples" / f"{pick}.csv").read_bytes())]
    rs, errs = [], []
    for n, raw in files:
        try: rs.append(analyze(n, raw, kind))
        except Exception as e: errs.append((n, str(e)))
    with right:
        for n, e in errs: st.error(f"Couldn't read **{n}**: {e}")
        if len(rs) == 1:
            detail(rs[0])
            downloads(rs, Path(rs[0]["name"]).stem)
        elif rs:
            cnt = pd.Series([status(r)[0] for r in rs]).value_counts()
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Spectra", len(rs)); m2.metric("Identified", int(cnt.get("Identified", 0)))
            m3.metric("Rubber suggestions", int(cnt.get("Rubber suggestion", 0))); m4.metric("Not sure", int(cnt.get("Not sure", 0)))
            T = pd.DataFrame([{"File": r["name"], "Status": status(r)[0], "Result": status(r)[1],
                               "Model score": r["out"]["candidates"][0]["prob"], "Library match": r["out"]["candidates"][0]["match"],
                               "Bands found": f"{sum(e[2] for e in r['ev'])}/{len(r['ev'])}" if r["ev"] else "—"} for r in rs])
            st.dataframe(T, hide_index=True, width="stretch",
                         column_config={"Model score": st.column_config.ProgressColumn(format="%.2f", min_value=0, max_value=1),
                                        "Library match": st.column_config.ProgressColumn(format="%.2f", min_value=0, max_value=1)})
            downloads(rs, "batch")
            st.divider()
            which = st.selectbox("Inspect a spectrum", [r["name"] for r in rs])
            detail(next(r for r in rs if r["name"] == which), key="b")

# ---------------------------------------------------------------- Accuracy
with acc:
    st.markdown("Scored once on spectra kept out of training, including a lab the model never saw.")
    for key, blurb in [("New lab (Jung 2018)", "A lab whose spectra were never used for training."),
                       ("Weathered particles (FLOPP-e)", "Plastic particles collected from the environment.")]:
        r = R[key]
        with st.container(border=True):
            st.markdown(f"**{key}** · {r['n']} spectra  \n<span style='color:#6b7280'>{blurb}</span>", unsafe_allow_html=True)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Right when it answered", f"{r['accuracy_when_answered']:.1%}")
            m2.metric("Answered", f"{r['answered']:.1%}")
            m3.metric("Forced to answer all", f"{r['accuracy']:.1%}")
            m4.metric("Plain library match", f"{r['library_match']:.1%}")
    u = R["Materials it was never taught"]
    with st.container(border=True):
        st.markdown(f"**Materials it was never taught** · {u['n']} spectra")
        st.metric("Correctly said “not sure”", f"{u['correctly_not_sure']:.0%}")
        st.caption("This is the weakest result. It often gives a confident answer for materials outside its training. Treat any answer on an unusual sample with care.")
    rs_ = R.get("Rubber screen")
    if rs_:
        with st.container(border=True):
            st.markdown(f"**Rubber screen** · {rs_['references']} reference spectra · <span style='color:#b45309'>not validated</span>", unsafe_allow_html=True)
            m1, m2, m3 = st.columns(3)
            m1.metric("Rubbers covered", len(rs_["reference_counts"]))
            m2.metric("Non-rubber dev spectra flagged", f"{rs_['dev_nonrubber_flagged']:.1%}")
            ok = sum(c["passed"] and c["suggested"] == c["true_label"] for c in rs_["checks"])
            m3.metric("Other-lab checks right", f"{ok} of {len(rs_['checks'])}")
            st.caption(", ".join(f"{k} ({v})" for k, v in rs_["reference_counts"].items()) + ". " + rs_["note"])
    st.markdown("#### By material")
    t = pd.read_csv(HERE / "docs" / "results_by_material.csv")
    t["Answered"] = t.answered / t.n; t["Right when answered"] = (t.answered_correct / t.answered.replace(0, np.nan)).fillna(0)
    st.dataframe(t.rename(columns={"test": "Test", "material": "Material", "n": "Spectra"})[["Test", "Material", "Spectra", "Answered", "Right when answered"]],
                 hide_index=True, width="stretch",
                 column_config={"Answered": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1),
                                "Right when answered": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1)})
    st.info("**Limits:** PE and PP make up most of the test spectra. Several materials have few or no test spectra, and rubbers are only screened, not identified.")

# ---------------------------------------------------------------- Data
with data:
    st.markdown("Every spectrum Bandwise learns from is published, open data. Licenses differ, so this build is "
                "**free and non-commercial**. Full details: `docs/DATA_LICENSES.md`.")
    st.dataframe(pd.DataFrame([
        ("Villegas-Camacho et al. 2024 (FTIR-Plastics C4)", "Training", "CC BY 4.0", "✅"),
        ("Kedzierski et al. 2019", "Training", "Not stated", "❓"),
        ("De Frond et al. 2021 (FLOPP)", "Training", "CC BY-NC 4.0", "❌"),
        ("De Frond et al. 2021 (FLOPP-e)", "Sealed test", "CC BY-NC 4.0", "❌"),
        ("Jung et al. 2018", "Sealed test", "Not stated", "❓"),
        ("Primpke et al. 2018", "Rubber references", "CC BY 4.0", "✅"),
        ("Cowger et al. 2024 (plate reader)", "Excluded (rubbers failed inspection)", "CC BY-NC 4.0", "—"),
    ], columns=["Source", "Used for", "License", "Commercial use OK"]), hide_index=True, width="stretch")
    st.markdown("**Data problems found along the way**")
    st.markdown("- **Villegas-Camacho C4:** a model trained only on other labs calls 151 of 500 spectra labeled polystyrene "
                "polypropylene. They show PP's CH₃ band near 1376 cm⁻¹ and lack polystyrene's ring bands near 700 and 756.\n"
                "- **Cowger et al. plate-reader rubbers:** of 33 spectra that passed a basic signal filter, those labeled silicone "
                "show no Si–CH₃ (1258) or Si–O–Si (1010–1090 cm⁻¹) bands, and most nitrile and natural-rubber spectra are featureless. "
                "They were excluded.")
    st.caption("Band assignments for rubbers come from: " + BAND_SOURCES + " They are pending review by a chemist.")

# ---------------------------------------------------------------- How it works
with how:
    st.markdown(f"""
1. **Clean the spectrum.** Converted to absorbance, placed on a common 680–3600 cm⁻¹ grid, and the CO₂ / diamond-ATR regions are ignored.
2. **Remove baseline and thickness effects.** A smoothed first derivative, scaled to unit variance.
3. **Two independent checks.** A classifier trained on {R['train_n']:,} spectra gives a *model score*, and the spectrum is compared with every reference for a *library match*.
4. **Answer only when both agree strongly.** Model score at least {TP:.2f} **and** library match at least {TM:.2f}. Otherwise it says *not sure*.
5. **Rubber screen.** If there's no confident answer, the spectrum is compared with rubber reference spectra. A close match is shown as an unvalidated suggestion.
6. **Show the evidence.** Expected bands for the top candidate are checked against the peaks in your spectrum. The bands explain the answer; they don't make it.

**Main model classes ({len(R['classes'])}):** {", ".join(R['classes'])}.
**Rubber screen:** {", ".join(sorted(set(B.get('rub_y', []))))}.

Intended as a first-pass ID reviewed by a person, not for safety, regulatory or legal decisions.
""")
