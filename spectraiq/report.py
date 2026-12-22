"""PDF report: a summary table, then one page per spectrum with the plot, verdict and band evidence."""
import io, datetime
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from .core import GRID, KEEP, clean

GREEN, AMBER, RED, BLUE, GRAY = "#15803d", "#b45309", "#b91c1c", "#2563eb", "#9ca3af"


def _verdict(r):
    o = r["out"]
    if o["sure"]: return o["label"], GREEN, "Identified"
    if r.get("rubber") and r["rubber"]["passed"]: return f"{r['rubber']['label']}?", AMBER, "Rubber suggestion (unvalidated)"
    return f"Not sure (closest: {o['candidates'][0]['label']})", AMBER, "Not sure"


def build_pdf(results, cutoffs, version=""):
    buf = io.BytesIO(); now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with PdfPages(buf) as pdf:
        # --- summary
        fig = plt.figure(figsize=(8.27, 11.69)); fig.text(.07, .95, "SpectraIQ report", size=20, weight="bold")
        fig.text(.07, .925, f"{len(results)} spectra · generated {now} {version}", size=9, color="#6b7280")
        fig.text(.07, .9, f"Answers only when the top model score beats the runner-up by ≥ {cutoffs[0]:.2f} and ≥ {cutoffs[1]:.0%} of expected bands are found. "
                          "Scores rank candidates; they are not probabilities.", size=8, color="#6b7280")
        rows = []
        for r in results:
            v, col, kind = _verdict(r); c0 = r["out"]["candidates"][0]
            rows.append([r["name"][:38], v[:34], f"{c0['prob']:.2f}", f"{c0['match']:.2f}", kind])
        ax = fig.add_axes([.07, .08, .86, .78]); ax.axis("off")
        t = ax.table(cellText=rows or [["—"] * 5], colLabels=["File", "Result", "Model", "Library", "Status"],
                     loc="upper left", cellLoc="left", colWidths=[.33, .3, .08, .08, .21])
        t.auto_set_font_size(False); t.set_fontsize(7.5); t.scale(1, 1.35)
        for (i, j), cell in t.get_celld().items():
            cell.set_edgecolor("#e5e7eb")
            if i == 0: cell.set_facecolor("#f3f4f6"); cell.set_text_props(weight="bold")
            elif j == 4: cell.set_text_props(color=GREEN if rows[i - 1][4] == "Identified" else AMBER)
        fig.text(.07, .03, "First-pass identification for review by a person. Not for safety, regulatory or legal decisions.", size=7, color="#6b7280")
        pdf.savefig(fig); plt.close(fig)
        # --- one page per spectrum
        for r in results:
            v, col, kind = _verdict(r); o = r["out"]; c0 = o["candidates"][0]
            fig = plt.figure(figsize=(8.27, 11.69))
            fig.text(.07, .95, r["name"], size=13, weight="bold"); fig.text(.07, .92, kind.upper(), size=8, color=col, weight="bold")
            fig.text(.07, .895, v, size=17, weight="bold", color="#111827")
            bf = o.get("bands_found"); bt = "no band list" if bf is None else f"{bf:.0%} (needs {cutoffs[1]:.0%})"
            fig.text(.07, .87, f"Margin {o['margin']:.2f} (needs {cutoffs[0]:.2f}) · Bands found {bt} · Library match {c0['match']:.2f} (shown, not used)", size=8.5, color="#374151")
            ax = fig.add_axes([.08, .5, .86, .33])
            ax.plot(GRID, np.where(KEEP, clean(r["A"]), np.nan), color=BLUE, lw=1.1, label="Spectrum")
            if r.get("ref") is not None:
                ax.plot(GRID, np.where(KEEP, clean(r["ref"]), np.nan) - 1.1, color=GRAY, lw=1, label=r.get("ref_label", "Reference"))
            for b, why, hit, at in r["ev"]:
                ax.axvspan((at if hit else b) - 6, (at if hit else b) + 6, color=GREEN if hit else RED, alpha=.15 if hit else .08, lw=0)
            ax.set_xlim(3600, 680); ax.set_yticks([]); ax.set_xlabel("Wavenumber (cm⁻¹)", size=8); ax.tick_params(labelsize=7)
            ax.legend(fontsize=7, loc="upper left", frameon=False); [s.set_visible(False) for s in (ax.spines["top"], ax.spines["right"])]
            y = .44
            fig.text(.07, y, "Top candidates", size=10, weight="bold"); y -= .022
            for c in o["candidates"]:
                fig.text(.09, y, f"{c['label']:<24} model {c['prob']:.2f}   library {c['match']:.2f}", size=8.5, family="monospace"); y -= .018
            if r["ev"]:
                y -= .012; fig.text(.07, y, f"Expected {c0['label']} bands: {sum(e[2] for e in r['ev'])} of {len(r['ev'])} found", size=10, weight="bold"); y -= .022
                for b, why, hit, at in r["ev"]:
                    fig.text(.09, y, f"{'✓' if hit else '✗'}  {b:>5} cm⁻¹  {why:<34} {f'found at {at:.0f}' if hit else 'missing'}", size=8,
                             family="monospace", color="#111827" if hit else RED); y -= .017
            if r.get("rubber") and r["rubber"]["passed"]:
                y -= .012; rb = r["rubber"]
                fig.text(.07, y, f"Rubber screen: closest reference {rb['label']} (match {rb['match']:.2f}). Unvalidated suggestion.", size=8.5, color=AMBER)
            pdf.savefig(fig); plt.close(fig)
    return buf.getvalue()
