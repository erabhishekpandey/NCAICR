"""Bar charts as plain SVG, so that they need no chart library."""
import math

from django.template.loader import render_to_string


def bars(rows, unit, label, highlight=None, height=240):
    """rows: list of (short label, value, tooltip text)."""
    width, left, right, top, bottom = 720, 44, 8, 16, 28
    peak = max([v for _, v, _ in rows] + [1])
    raw = peak / 4
    power = 10 ** math.floor(math.log10(raw))
    step = next(m * power for m in (1, 2, 2.5, 5, 10) if m * power >= raw)
    ceiling = step * math.ceil(peak / step)
    plot_w, plot_h = width - left - right, height - top - bottom
    slot = plot_w / len(rows)
    bar_w = min(slot - 4, 40)

    def y(value):
        return round(top + plot_h * (1 - value / ceiling), 1)

    marks = []
    for i, (name, value, tip) in enumerate(rows):
        x = left + slot * i + (slot - bar_w) / 2
        h = plot_h * value / ceiling
        r = min(4, h)
        base = top + plot_h
        path = (f"M{x:.1f} {base}V{base - h + r:.1f}q0-{r:.1f} {r:.1f}-{r:.1f}h{bar_w - 2 * r:.1f}"
                f"q{r:.1f} 0 {r:.1f} {r:.1f}V{base}Z") if h > 0.3 else ""
        marks.append({"path": path, "name": name, "tip": tip, "cx": round(x + bar_w / 2, 1),
                      "slot_x": round(left + slot * i, 1), "on": highlight == i})
    ticks = [{"y": y(step * n), "text": f"{step * n:g}"} for n in range(round(ceiling / step) + 1)]
    return render_to_string("tools/_bars.html", {
        "marks": marks, "ticks": ticks, "unit": unit, "label": label, "width": width, "height": height,
        "left": left, "end": width - right, "slot": round(slot, 1), "top": top, "plot_h": plot_h,
        "base": height - 8,
    })
