"""Layout of the band labels printed above the spectrum chart (display only, no chemistry)."""

def band_labels(ev, same=4, gap=40):
    """Turn `explain()` rows into chart labels that don't print on top of each other.

    Each label sits at the found position (hit) or the expected position (miss).
    Labels of the same status within `same` cm⁻¹ merge into one (e.g. two expected bands
    matched to the same peak). Labels closer than `gap` cm⁻¹ go on separate rows.
    `gap` is about one rotated label's width on a typical chart (~3-4 cm⁻¹ per pixel).
    Returns dicts with x, text, hit, hover and row (0 = nearest the plot)."""
    pts = sorted(((at if hit else b), b, why, hit) for b, why, hit, at in ev)
    out = []
    for x, b, why, hit in pts:
        note = f"{why} (expected {b}, found at {x:.0f})" if hit else f"{why} (expected {b}, missing)"
        if out and out[-1]["hit"] == hit and x - out[-1]["x"] <= same:
            out[-1]["hover"] += "<br>" + note; continue
        out.append(dict(x=x, text=f"{x:.0f}", hit=hit, hover=note))
    last = []                       # rightmost x placed on each row
    for lab in out:
        row = next((i for i, x in enumerate(last) if lab["x"] - x >= gap), len(last))
        if row == len(last): last.append(lab["x"])
        else: last[row] = lab["x"]
        lab["row"] = row
    return out
