"""Render all README charts & visual tables (light + dark SVG) from published results/.
usage: python3 scripts/charts.py -> assets/*.svg

Reads:
  - results/real/                 (Claude Opus 5.5, Claude Code, pre-registered)
  - results/real_gemini_neon/     (Gemini 4 Neon XHigh, Antigravity CLI, generalisation)
  - results/real_gemini_hydrogen/ (Gemini 4 Hydrogen XHigh, Antigravity CLI, cross-tier)
  - results/real_deepseek_1214/   (DeepSeek V4.1 Flash-1214, Claude Code, generalisation)
  - results/community/gemini-helium-xhigh__antigravity/ (community, estimated pricing)
  - results/real_gpt_astra/       (GPT-6.3 Astra High, Codex CLI, cross-harness)
Palette: nonhuman brand system (Ink / Bone / Volt Dark / Moss Light / high-contrast Orange comparator / model accents).
"""
import argparse, csv, json, math, os, random, statistics as st
from pathlib import Path
from xml.etree import ElementTree as ET

if __package__:
    from . import benchmark_figures
else:
    import benchmark_figures

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, OUT = os.path.join(ROOT, "results"), os.path.join(ROOT, "assets")


THEME = {
    "light": dict(canvas="#ffffff", muted="#60606a",
        t1="#09090b", t2="#3f3f46", t3="#71717a", grid="#e4e4e7", gap="#ffffff",
        brand="#4d7c0f", brand_bg="#ecfccb", comp="#ea580c",
        model_opus="#2563eb", model_neon="#4d7c0f", model_hydro="#7c3aed", model_ds="#0891b2", model_astra="#be185d",
        s=["#64748b", "#2563eb", "#059669", "#d97706"],
        s_anat=["#2563eb", "#ea580c", "#059669", "#d97706"],
        tile="#faf9f5", tile_alt="#f4f3ee", border="#e4e4e7",
    ),
    "dark": dict(canvas="#09090b", muted="#a1a1aa",
        t1="#faf9f5", t2="#d4d4d8", t3="#8e8e98", grid="#242429", gap="#0d1117",
        brand="#c8ff2e", brand_bg="#1f2912", comp="#f97316",
        model_opus="#60a5fa", model_neon="#c8ff2e", model_hydro="#a78bfa", model_ds="#22d3ee", model_astra="#f472b6",
        s=["#94a3b8", "#60a5fa", "#34d399", "#fbbf24"],
        s_anat=["#60a5fa", "#f97316", "#34d399", "#fbbf24"],
        tile="#111114", tile_alt="#17171c", border="#27272a",
    ),
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
ARMS = ["baseline", "ponytail", "nonhuman"]
NAME = {"baseline": "No skill", "ponytail": "Ponytail", "nonhuman": "nonhuman"}
TASKS = [f"h{i:02d}" for i in range(1, 17)]
REPO_GROUPS = [
    ("ansible/ansible", [f"h{i:02d}" for i in range(1, 7)]),
    ("internetarchive/openlibrary", [f"h{i:02d}" for i in range(7, 13)]),
    ("qutebrowser/qutebrowser", [f"h{i:02d}" for i in range(13, 17)]),
]


def load_dataset(subdir, grades_file, *, cw_w=1.25, cr_w=0.05, out_w=5.0, has_cw=True, usd_per_1m=None):
    d = os.path.join(RES, subdir)
    runs = {(r["task"], r["arm"]): r for r in csv.DictReader(open(os.path.join(d, "billed_runs.csv"))) if r["task"] in TASKS}
    grades = {}
    for l in open(os.path.join(d, grades_file)):
        g = json.loads(l)
        if "excluded" not in g:
            grades[(g["task"], g["arm"])] = g
    valid = [t for t in TASKS if grades.get((t, "gold"), {}).get("resolved")]
    cost = lambda r: float(r["in"]) + cw_w * float(r["cw"]) + cr_w * float(r["cr"]) + out_w * float(r["out"])
    tot = {a: sum(cost(runs[(t, a)]) for t in valid) for a in ARMS}
    rel = {a: tot[a] / tot["baseline"] for a in ARMS}
    usd = {a: tot[a] * usd_per_1m / 1e6 for a in ARMS} if usd_per_1m is not None else None
    rng = random.Random(0)
    ci = {}
    for a in ARMS:
        bs = sorted(
            sum(cost(runs[(t, a)]) for t in s) / sum(cost(runs[(t, "baseline")]) for t in s)
            for s in (rng.choices(valid, k=len(valid)) for _ in range(10000))
        )
        ci[a] = (1.0, 1.0) if a == "baseline" else (bs[250], bs[9749])
    nh_vs_pt = tot["nonhuman"] / tot["ponytail"]
    nh_lt_pt = sum(cost(runs[(t, "nonhuman")]) < cost(runs[(t, "ponytail")]) for t in valid)
    calls = {a: st.mean(float(runs[(t, a)]["calls"]) for t in valid) for a in ARMS}
    resolved = {a: sum(bool(grades[(t, a)]["resolved"]) for t in valid) for a in ARMS}
    cheaper = {a: sum(cost(runs[(t, a)]) < cost(runs[(t, "baseline")]) for t in valid) for a in ARMS}
    per_task = {t: {a: cost(runs[(t, a)]) / cost(runs[(t, "baseline")]) for a in ARMS} for t in valid}

    xs_n = [float(runs[(t, a)]["calls"]) for t in valid for a in ARMS]
    ys_c = [cost(runs[(t, a)]) for t in valid for a in ARMS]
    mx, my = st.mean(xs_n), st.mean(ys_c)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs_n, ys_c))
    vx = sum((x - mx) ** 2 for x in xs_n)
    vy = sum((y - my) ** 2 for y in ys_c)
    slope = cov / vx
    slope_pct = slope / my * 100.0
    corr = cov / math.sqrt(vx * vy)

    parts = {a: {"prefix": [], "growth": [], "output": [], "thinking": []} for a in ARMS}
    calls_path = os.path.join(d, "billed_calls.csv")
    if os.path.exists(calls_path):
        by = {}
        for c in csv.DictReader(open(calls_path)):
            if c["task"] in valid:
                by.setdefault((c["task"], c["arm"]), []).append(
                    {k: (float(v) if k not in ("agent", "task", "arm") else v) for k, v in c.items()}
                )
        for (t, a), L in by.items():
            L.sort(key=lambda x: x["call"])
            N, P = len(L), L[0]["ctx"]
            th = out_w * sum(x["think"] for x in L)
            out_vis = out_w * sum(x["out"] for x in L) - th
            if has_cw:
                pref = cr_w * N * P + (cw_w - cr_w) * L[0]["cw"]
                grow = sum(x["in"] for x in L) + cw_w * sum(x["cw"] for x in L[1:]) + cr_w * (sum(x["cr"] for x in L) - N * P + L[0]["cw"])
            else:
                pref = L[0]["in"] + cr_w * L[0]["cr"] + cr_w * sum(min(P, x["cr"]) for x in L[1:])
                grow = sum(x["in"] for x in L[1:]) + cr_w * sum(max(0.0, x["cr"] - P) for x in L[1:])
            parts[a]["prefix"].append(pref)
            parts[a]["growth"].append(grow)
            parts[a]["output"].append(out_vis)
            parts[a]["thinking"].append(th)
    else:
        for t in valid:
            for a in ARMS:
                r = runs[(t, a)]
                N, P = float(r["calls"]), float(r["ctx0"])
                in_t, cr_t, out_t, th_t = float(r["in"]), float(r["cr"]), float(r["out"]), float(r["think"])
                pref = P + cr_w * (N - 1.0) * P
                grow = (in_t - P) + cr_w * (cr_t - (N - 1.0) * P)
                th = out_w * th_t
                out_vis = out_w * (out_t - th_t)
                parts[a]["prefix"].append(pref)
                parts[a]["growth"].append(grow)
                parts[a]["output"].append(out_vis)
                parts[a]["thinking"].append(th)

    anat = {a: {k: st.mean(v) for k, v in parts[a].items()} for a in ARMS}
    return dict(
        valid=valid, tot=tot, rel=rel, usd=usd, ci=ci, nh_vs_pt=nh_vs_pt, nh_lt_pt=nh_lt_pt,
        calls=calls, resolved=resolved, cheaper=cheaper, per_task=per_task, anat=anat,
        slope=slope, slope_pct=slope_pct, corr=corr,
    )


OPUS = load_dataset("real", "grades_heldout.jsonl", cw_w=1.25, cr_w=0.05, out_w=5.0, has_cw=True)
NEON = load_dataset("real_gemini_neon", "grades_neon.jsonl", cw_w=1.0, cr_w=0.05, out_w=5.0, has_cw=False, usd_per_1m=3.0)
HYDRO = load_dataset("real_gemini_hydrogen", "grades_hydrogen.jsonl", cw_w=1.0, cr_w=0.05, out_w=5.0, has_cw=False, usd_per_1m=1.5)
DS1214 = load_dataset("real_deepseek_1214", "grades_ds_1214.jsonl", cw_w=1.0, cr_w=0.02, out_w=4.0, has_cw=False, usd_per_1m=0.30)
HELIUM = load_dataset("community/gemini-helium-xhigh__antigravity", "grades.jsonl", cw_w=1.0, has_cw=False, usd_per_1m=1.5)
ASTRA = load_dataset("real_gpt_astra", "grades_astra.jsonl", cw_w=1.25, cr_w=0.05, out_w=5.0, has_cw=False, usd_per_1m=8.0)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, fill, size=13, weight=400, anchor="start", halo=None, halo_w=3, mono=False):
    h = f' stroke="{halo}" stroke-width="{halo_w}" paint-order="stroke" stroke-linejoin="round"' if halo else ""
    ff = f' font-family="{MONO}"' if mono else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{ff}{h}>{esc(s)}</text>'


def optic_dots(cx, cy, color):
    return (
        f'<circle cx="{cx:.1f}" cy="{cy-2.4:.1f}" r="1.8" fill="{color}"/>'
        f'<circle cx="{cx-2.6:.1f}" cy="{cy+2.0:.1f}" r="1.8" fill="{color}"/>'
        f'<circle cx="{cx+2.6:.1f}" cy="{cy+2.0:.1f}" r="1.8" fill="{color}"/>'
    )


def svg(w, h, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="{FONT}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>{body}</svg>\n'
    )


def hero_specs(T):
    return [
        ("opus", "Claude Opus 5.5", "Claude Code · pre-registered", OPUS, T["model_opus"]),
        ("neon", "Gemini 4 Neon XHigh", "Antigravity CLI · generalisation", NEON, T["model_neon"]),
        ("hydrogen", "Gemini 4 Hydrogen XHigh", "Antigravity CLI · cross-tier", HYDRO, T["model_hydro"]),
        ("deepseek", "DeepSeek V4.1 Flash-1214", "Claude Code · generalisation", DS1214, T["model_ds"]),
        ("helium", "Gemini Helium XHigh", "Antigravity CLI (community)", HELIUM, T["brand"]),
        ("astra", "GPT-6.3 Astra High", "Codex CLI · cross-harness", ASTRA, T["model_astra"]),
    ]


def rules_panel(T):
    rows = [
        ("01", "Fewer calls",
         "Batch independent tool calls; read targeted line ranges once; one edit per file;",
         "verify once; check every requirement against the diff before replying."),
        ("02", "Cut output, never contract",
         "No narration, recap, or re-printed code; minimal diffs; reuse before writing.",
         "Keep exact spec names and every required case — smallest diff ≠ smallest behaviour."),
        ("03", "Keep what agents need",
         "Typed signatures (codebase convention); a one-line comment only for a non-obvious",
         "invariant or security reason; at most one compact test for new non-trivial logic."),
        ("04", "Small tool output",
         "Use quiet flags (-q), | tail, and grep for failures; never dump whole logs,",
         "directory trees, or cut off the failing error line."),
        ("05", "Never cut security guards",
         "Keep input validation, auth, escaping, path-traversal guards, bounds/overflow",
         "checks, and data-loss error handling intact on every entry point."),
    ]
    w, hdr_h, rh = 900, 44, 56
    h = hdr_h + len(rows) * rh + 8
    b = f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="{T["tile"]}" stroke="{T["border"]}" stroke-width="1"/>'
    b += optic_dots(22, 22, T["brand"])
    b += text(34, 27, "Five operational rules", T["t1"], 13.5, 650)
    b += text(w - 20, 26, "~700 tokens · SKILL.md v1.2 · AGENTS.md", T["t3"], 11, 400, "end", mono=True)
    b += f'<line x1="0.5" y1="{hdr_h}" x2="{w-0.5}" y2="{hdr_h}" stroke="{T["grid"]}" stroke-width="1"/>'
    for i, (num, title, l1, l2) in enumerate(rows):
        y = hdr_h + i * rh
        if i % 2 == 1:
            b += f'<rect x="1" y="{y}" width="{w-2}" height="{rh}" fill="{T["tile_alt"]}"/>'
        if i > 0:
            b += f'<line x1="20" y1="{y}" x2="{w-20}" y2="{y}" stroke="{T["grid"]}" stroke-width="0.8"/>'
        is_sec = num == "05"
        pill_fg = T["brand"] if not is_sec else T["s"][2]
        b += f'<rect x="20" y="{y+16}" width="32" height="24" rx="5" fill="{T["brand_bg"] if not is_sec else T["grid"]}"/>'
        b += text(36, y + 32, num, pill_fg, 12, 750, "middle", mono=True)
        b += text(66, y + 32, title, T["t1"], 13, 650)
        b += text(268, y + 23, l1, T["t2"], 11.8, 400)
        b += text(268, y + 40, l2, T["t2"], 11.8, 400)
    return svg(w, h, b, "Five operational rules of nonhuman v1.2")


def build():
    files = {}
    for mode, theme in THEME.items():
        images = benchmark_figures.render(theme, hero_specs(theme), TASKS, REPO_GROUPS)
        images["rules"] = rules_panel(theme)
        for name, svg_text in images.items():
            ET.fromstring(svg_text)
            files[Path(OUT) / f"{name}-{mode}.svg"] = svg_text.encode("utf-8")
    return files


def main():
    parser = argparse.ArgumentParser(description="Rebuild the README and report figures.")
    parser.add_argument("--check", action="store_true", help="Fail on missing or stale SVGs without writing")
    args = parser.parse_args()
    files = build()
    if not args.check:
        Path(OUT).mkdir(exist_ok=True)
    stale = []
    for path, payload in files.items():
        if path.exists() and path.read_bytes() == payload:
            continue
        if args.check:
            stale.append(path.name)
        else:
            path.write_bytes(payload)
    if stale:
        raise SystemExit("Run python3 scripts/charts.py to refresh " + ", ".join(stale))
    print("Verified" if args.check else "Rendered", len(files), "SVGs")


if __name__ == "__main__":
    main()
