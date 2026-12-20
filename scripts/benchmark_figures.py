"""Editable SVG layouts. All ratios, counts and intervals come from charts.py."""

from html import escape
from math import ceil

CARD_W, CARD_H, GAP = 552, 242, 16
BASELINE_Y = 94
DOT_SCALE = 75  # SVG units per unit of cost ratio, shared by every card
SERIES = ("nonhuman", "ponytail")
FONT = "Helvetica Neue,Helvetica,Arial,sans-serif"
MONO = "Menlo,Consolas,monospace"


class Figure:
    def __init__(self, theme):
        self.t = theme
        self.elements = []

    def add(self, element):
        self.elements.append(element)

    def line(self, x, y, x2, y2, color="border", width=1, dash=""):
        style = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{self.t[color]}" stroke-width="{width}"{style}/>'
        )

    def text(self, x, y, value, size, color="t1", weight=400, align="start", mono=False, spacing=0):
        self.add(
            f'<text x="{x:.2f}" y="{y}" text-anchor="{align}" font-family="{MONO if mono else FONT}" font-size="{size}" font-weight="{weight}" letter-spacing="{spacing}" fill="{self.t[color]}">{escape(value)}</text>'
        )

    def dot(self, x, y, r, color="brand"):
        self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{self.t[color]}"/>')

    def optics(self, x, y):
        for dx, dy in ((0, -4), (-4.6, 3.2), (4.6, 3.2)):
            self.dot(x + dx, y + dy, 3)

    def marker(self, x, y, arm, small=False):
        if arm == "nonhuman":
            self.dot(x, y, 4.5 if small else 6.5)
        else:
            r = 3.5 if small else 4.5
            self.add(
                f'<rect x="{x - r:.2f}" y="{y - r:.2f}" width="{2 * r}" height="{2 * r}" fill="{self.t["canvas"]}" stroke="{self.t["comp"]}" stroke-width="1.8"/>'
            )

    def svg(self, w, h, title, description, canvas=False):
        body = "\n".join(self.elements)
        background = f'<rect width="{w}" height="{h}" fill="{self.t["canvas"]}"/>' if canvas else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">\n'
            f"<title>{escape(title)}</title>\n<desc>{escape(description)}</desc>\n{background}\n{body}\n</svg>\n"
        )


def change(data):
    value = 100 * (data["rel"]["nonhuman"] - 1)
    return f"{value:+.0f}%".replace("-", "−") if abs(value) >= 0.5 else "0%"


def tile(fig, request=False):
    dash = ' stroke-dasharray="5 5"' if request else ""
    fig.add(
        f'<rect x=".5" y=".5" width="{CARD_W - 1}" height="{CARD_H - 1}" rx="10" fill="{fig.t["tile"]}" stroke="{fig.t["border"]}"{dash}/>'
    )
    fig.optics(34, 34)
    fig.line(26, 61, 526, 61)
    fig.line(26, 188, 526, 188)


def card(fig, spec, groups):
    slug, name, subtitle, data, _ = spec
    tile(fig)
    fig.text(54, 41, name, 21, weight=700, spacing=-0.55)
    fig.text(526, 40, subtitle.split(" · ")[0], 16, "muted", align="end")
    fig.text(22, 134, change(data), 54, "brand", 700, mono=True, spacing=-2.4)
    fig.text(26, 164, "Est. cost vs. no skill" if slug == "helium" else "Billed cost vs. no skill", 16, "t2")
    tasks = data["valid"]
    # Preserve task order and direction. A cost overrun appears ABOVE the line.
    left, step = 247, 255 / (len(tasks) - 1)
    fig.add('<g class="task-costs">')
    for _, group in groups[1:]:
        x = left + (tasks.index(group[0]) - 0.5) * step
        fig.line(x, 76, x, 149)
    fig.line(left - 7, BASELINE_Y, 509, BASELINE_Y, "muted", 1.3, "4 3")
    for k, task in enumerate(tasks):
        ratio = data["per_task"][task]["nonhuman"]
        x = left + k * step
        y = BASELINE_Y + (1 - ratio) * DOT_SCALE
        if not 73 <= y <= 150:
            raise ValueError(f"{slug} {task} exceeds card range. Adjust the shared DOT_SCALE.")
        fig.add(f'<g data-task="{task}" data-ratio="{ratio:.6f}"><title>{task} · {ratio:.3f}×</title>')
        fig.line(x, BASELINE_Y, x, y, "muted", 1.5)
        fig.dot(x, y, 4.6, "brand" if ratio < 1 else "t1")
        fig.add("</g>")
    fig.add("</g>")
    fig.text(375, 171, "Cost per task  ·  dashed = no skill", 15, "t2", align="middle")
    fig.text(26, 222, f"{data['resolved']['nonhuman']}/{len(tasks)}", 17, weight=700, mono=True)
    fig.text(87, 222, "resolved", 16, "muted")
    fig.text(229, 222, "Calls per run", 16, "muted")
    calls = data["calls"]
    fig.text(
        526, 222, f"{calls['baseline']:.1f} → {calls['nonhuman']:.1f}", 17, weight=600, align="end", mono=True
    )


def request_card(fig):
    tile(fig, True)
    fig.text(54, 41, "Request a benchmark", 21, weight=700, spacing=-0.55)
    fig.text(526, 40, "GitHub Issues", 16, "muted", align="end")
    fig.text(26, 117, "Which model next?", 31, weight=700, spacing=-1)
    fig.text(26, 153, "Suggest a model and the tool you use to run it.", 18, "t2")
    fig.text(26, 222, "SWE-Bench Pro", 16, "muted")
    fig.text(526, 222, "Open an issue ↗", 17, "brand", 600, "end")


def cards(theme, specs, groups):
    combined = Figure(theme)
    assets = {}
    for i, spec in enumerate([*specs, None]):
        fig = Figure(theme)
        if spec:
            slug, name, _, data, _ = spec
            card(fig, spec, groups)
            kind = "estimated" if slug == "helium" else "billed"
            title = f"{name} · {change(data)} {kind} cost vs. no skill"
            desc = "One dot per task in ID order. Below the dashed line means cheaper. Calls show no skill then nonhuman."
        else:
            slug, title, desc = "request", "Request a benchmark", "Suggest a model and harness on GitHub."
            request_card(fig)
        assets["card-" + slug] = fig.svg(CARD_W, CARD_H, title, desc)
        if spec is None and len(specs) % 2 == 0:
            continue
        combined.add(
            f'<g transform="translate({(i % 2) * (CARD_W + GAP)} {(i // 2) * (CARD_H + GAP)})"><title>{escape(title)}</title>'
        )
        combined.elements.extend(fig.elements)
        combined.add("</g>")
    rows = ceil(len(specs) / 2)
    assets["hero"] = combined.svg(
        2 * CARD_W + GAP,
        rows * (CARD_H + GAP) - GAP,
        "nonhuman results by model",
        "Each dot compares one task with the same task without a skill.",
    )
    return assets


def header(fig, no, title, subtitle):
    fig.optics(42, 32)
    fig.text(64, 38, "SWE-BENCH PRO   /   HARD", 14, "t2", 500, mono=True, spacing=1)
    fig.text(1084, 38, f"FIG.  {no:02}", 14, "muted", 500, "end", True, 0.7)
    fig.line(36, 60, 1084, 60)
    fig.text(35, 112, title, 36, weight=700, spacing=-1.4)
    fig.text(36, 145, subtitle, 17, "muted")
    fig.marker(842, 105, "nonhuman")
    fig.text(860, 111, "nonhuman v1.2", 17, weight=600)
    fig.marker(842, 137, "ponytail")
    fig.text(860, 143, "Ponytail", 17, "t2")


def summary(theme, specs, tasks):
    fig = Figure(theme)
    n = len(tasks)
    title = "Token cost by model"
    header(
        fig,
        1,
        title,
        f"{n} held-out tasks   ·   1 run per task and condition   ·   {n * 3 * len(specs)} runs",
    )

    def x(ratio):
        if not 0.4 <= ratio <= 1.1:
            raise ValueError("Extend the common forest plot axis to include the new interval.")
        return 330 + (ratio - 0.4) * 622

    end = 216 + len(specs) * 74
    for label, pos, anchor in [
        ("MODEL", 36, "start"),
        ("COST RATIO", 330, "start"),
        ("NO SKILL", x(1), "middle"),
        ("CHANGE", 892, "end"),
        ("RESOLVED", 1084, "end"),
    ]:
        fig.text(pos, 201, label, 14, "muted", 500, anchor, True, 0.65)
    for y in range(216, end + 1, 74):
        fig.line(36, y, 1084, y)
    for tick in range(4, 12):
        pos = x(tick / 10)
        fig.line(
            pos,
            216,
            pos,
            end,
            "muted" if tick == 10 else "border",
            1.6 if tick == 10 else 1,
            "5 4" if tick == 10 else "",
        )
        fig.text(pos, end + 25, f"{tick / 10:.1f}×", 15, "t1" if tick == 10 else "muted", 500, "middle", True)
    for i, (_, name, subtitle, data, _) in enumerate(specs):
        y = 253 + i * 74
        fig.text(36, y - 3, name, 19, weight=600, spacing=-0.45)
        fig.text(36, y + 20, subtitle.split(" · ")[0], 15, "muted")
        for j, arm in enumerate(SERIES):
            color = ["brand", "comp"][j]
            lo, hi = map(x, data["ci"][arm])
            cy = y - 11 + j * 22
            fig.line(lo, cy, hi, cy, color, 2.3 if j == 0 else 1.8)
            for z in (lo, hi):
                fig.line(z, cy - 5, z, cy + 5, color, 1.8)
            fig.marker(x(data["rel"][arm]), cy, arm)
        fig.text(892, y + 8, change(data), 25, "brand", 700, "end", True, -1)
        r = data["resolved"]
        fig.text(1084, y + 6, f"{r['baseline']}/{n} → {r['nonhuman']}/{n}", 18, "t1", 500, "end", True, -0.35)
    fig.line(36, end + 67, 60, end + 67, "t2", 1.5)
    for z in (36, 60):
        fig.line(z, end + 62, z, end + 72, "t2", 1.5)
    fig.text(72, end + 72, "95% CI from 10,000 paired bootstrap samples.", 16, "t2")
    fig.text(
        1084, end + 72, "Change and resolved counts compare nonhuman with no skill.", 16, "muted", align="end"
    )
    return fig.svg(
        1120,
        end + 102,
        title,
        "The dashed line marks the no-skill cost. Points show total cost ratios.",
        True,
    )


def by_task(theme, specs, tasks, groups):
    fig = Figure(theme)
    title = "Token cost by task"
    lower = sum(row[3]["cheaper"]["nonhuman"] for row in specs)
    header(fig, 2, title, f"nonhuman reduced cost in {lower} of {len(tasks) * len(specs)} model–task pairs.")
    positions = {}
    step = (680 - 16 * (len(groups) - 1)) / (len(tasks) - 1)
    for index, (repo, ids) in enumerate(groups):
        for task in ids:
            positions[task] = 315 + step * tasks.index(task) + 16 * index
        left, right = positions[ids[0]], positions[ids[-1]]
        fig.text((left + right) / 2, 199, repo.split("/")[-1], 17, "t2", 500, "middle")
        fig.line(left - 15, 212, right + 15, 212)
    for task, x in positions.items():
        fig.text(x, 236, task, 14, "muted", align="middle", mono=True)
    fig.text(36, 236, "MODEL", 14, "muted", 500, mono=True, spacing=0.5)
    fig.text(1084, 236, "CHEAPER", 14, "muted", 500, "end", True, 0.5)
    for i, (_, name, subtitle, data, _) in enumerate(specs):
        y = 295 + i * 109
        fig.line(36, y - 45, 1084, y - 45)
        fig.text(36, y + 4, name, 18, weight=600, spacing=-0.4)
        fig.text(36, y + 27, subtitle.split(" · ")[0], 15, "muted")
        fig.text(1084, y + 14, f"{data['cheaper']['nonhuman']}/{len(tasks)}", 18, "t1", 500, "end", True)
        for ratio in (0.5, 1, 1.5):
            cy = y - (ratio - 1) * 70
            fig.text(292, cy + 4, f"{ratio:g}×", 13, "t2" if ratio == 1 else "muted", 500, "end", True)
            fig.line(300, cy, 1010, cy, "t3" if ratio == 1 else "grid", 1, "4 4" if ratio == 1 else "")
        for task, x in positions.items():
            v = data["per_task"][task]
            ys = [y - (v[a] - 1) * 70 for a in SERIES]
            if min(ys) < y - 40 or max(ys) > y + 58:
                raise ValueError(f"Expand the shared per-task scale for {name} {task}")
            fig.line(x - 5, ys[0], x + 5, ys[1], "t3", 1.4)
            for arm, cx, cy in zip(SERIES, (x - 5, x + 5), ys):
                fig.marker(cx, cy, arm, small=True)
    end = 250 + len(specs) * 109
    fig.line(36, end, 1084, end)
    caption = "Dashed line = cost with no skill (1×). The last column counts tasks where nonhuman beat that baseline."
    fig.text(36, end + 37, caption, 16, "t2")
    return fig.svg(1120, end + 67, title, caption, True)


COMPONENTS = (
    ("prefix", "Prefix"),
    ("growth", "Context growth"),
    ("output", "Visible output"),
    ("thinking", "Thinking"),
)


def cost_header(fig, title, legend):
    fig.optics(42, 37)
    fig.text(64, 45, title, 26, weight=700, spacing=-0.8)
    fig.text(1084, 43, legend, 16, "muted", align="end")
    fig.line(36, 67, 1084, 67)


def component_label(fig, index, x, y):
    color = fig.t["s_anat"][index]
    fig.add(f'<rect x="{x}" y="{y - 11}" width="11" height="11" rx="2" fill="{color}"/>')
    fig.text(x + 19, y, COMPONENTS[index][1], 16, "t2", 500)


def cost_shares(theme, specs):
    fig = Figure(theme)
    title = "Cost mechanics"
    cost_header(fig, title, "Cost shares without a skill   ·   Call statistics across all three conditions")
    fig.text(36, 105, "MODEL", 14, "muted", 500, mono=True)
    starts = [303, 404, 568, 725]
    for index, x in enumerate(starts):
        component_label(fig, index, x, 105)
    fig.text(950, 105, "Per call¹", 16, "t2", 500, "end")
    fig.text(1084, 105, "Pearson r", 16, "t2", 500, "end")
    for i, (_, name, _, data, _) in enumerate(specs):
        y = 158 + i * 55
        fig.line(36, y - 34, 1084, y - 34)
        fig.text(36, y, name, 18, weight=600, spacing=-0.4)
        parts = data["anat"]["baseline"]
        for j, (key, _) in enumerate(COMPONENTS):
            share = parts[key] / sum(parts.values())
            fig.text(starts[j] + [64, 128, 114, 86][j], y, f"{share:.1%}", 17, "t1", 500, "end", True)
        fig.text(950, y, f"{data['slope_pct']:+.1f}%", 17, "t2", 500, "end", True)
        fig.text(1084, y, f"{data['corr']:.2f}", 17, "t1", 600, "end", True)
    bottom = 124 + 55 * len(specs)
    fig.line(36, bottom, 1084, bottom)
    note = "¹ Fitted change in cost per additional call, as a share of mean cost. Pearson r measures the correlation between calls and cost."
    fig.text(36, bottom + 34, note, 16, "muted")
    return fig.svg(1120, bottom + 60, title, note, True)


def cost_anatomy(theme, specs):
    fig = Figure(theme)
    title = "Cost per run"
    cost_header(fig, title, "Each model’s no-skill cost = 100%")
    for i, x in enumerate([36, 166, 355, 532]):
        component_label(fig, i, x, 105)
    for label, x in [("CALLS", 864), ("COST¹", 972), ("CHANGE", 1084)]:
        fig.text(x, 105, label, 14, "muted", 500, "end", True)
    arms = (("baseline", "No skill"), ("ponytail", "Ponytail"), ("nonhuman", "nonhuman"))
    scale = 638 / max(data["rel"][arm] for _, _, _, data, _ in specs for arm, _ in arms)
    for i, (_, name, _, data, _) in enumerate(specs):
        top = 127 + i * 149
        fig.line(36, top, 1084, top)
        fig.text(36, top + 29, name, 19, weight=600, spacing=-0.4)
        base = sum(data["anat"]["baseline"].values())
        for j, (arm, label) in enumerate(arms):
            y = top + 58 + j * 33
            color = "brand" if arm == "nonhuman" else "t2"
            fig.text(36, y, label, 16, color, 600 if arm == "nonhuman" else 400)
            x = 145
            parts = data["anat"][arm]
            for k, (key, _) in enumerate(COMPONENTS):
                width = parts[key] * scale / base
                if width > 0:
                    fig.add(
                        f'<rect x="{x:.2f}" y="{y - 14}" width="{max(0, width - 1.5):.2f}" height="16" rx="1.5" fill="{theme["s_anat"][k]}"/>'
                    )
                x += width
            delta = f"{data['rel'][arm] - 1:+.0%}".replace("-", "−") if j else "—"
            for column, value in [
                (864, f"{data['calls'][arm]:.1f}"),
                (972, f"{sum(parts.values()) / 1000:.1f}k"),
                (1084, delta),
            ]:
                fig.text(column, y, value, 17, color, 500, "end", True)
    bottom = 127 + len(specs) * 149
    fig.line(36, bottom, 1084, bottom)
    note = "¹ Mean cost in fresh input token equivalents. Each model has its own prices. Compare rows within a model."
    fig.text(36, bottom + 35, note, 16, "muted")
    return fig.svg(1120, bottom + 62, title, note, True)


def render(theme, specs, tasks, groups):
    if [task for _, ids in groups for task in ids] != tasks:
        raise ValueError("Task order must match the repository groups.")
    for slug, _, _, data, _ in specs:
        if data["valid"] != tasks:
            raise ValueError(f"{slug} is missing a valid gold control.")
    return {
        **cards(theme, specs, groups),
        "math-summary": cost_shares(theme, specs),
        "cost-anatomy": cost_anatomy(theme, specs),
        "benchmarks-summary": summary(theme, specs, tasks),
        "cost-per-task": by_task(theme, specs, tasks, groups),
    }
