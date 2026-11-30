# `nonhuman` Brand Guidelines

> **Identity:** Machine-native stealth minimalism — geometric, empirical, built for agents.

---

## 1. Brand Essence

`nonhuman` optimizes code and agent workflows for the next agent, not a human reader. The visual system mirrors that engineering philosophy: sharp low-poly geometry, high-contrast monochrome surfaces, and one unmistakable optical signal color.

- **Wordmark:** Always lowercase `nonhuman`, optionally terminated by the angled Volt/Moss prime slash (`nonhuman′`). Never capitalize as `NonHuman` or `NONHUMAN`.
- **Voice:** Exact, empirical, understated. Verified numbers (`−18%`, `−23%`, `16/16`, `513/516`) lead; no marketing hype or sparkle emojis.

---

## 2. Mascot & Visual Assets

The **`nonhuman` Phantom** is a low-poly faceted stealth-graphite cowl silhouette with an obtuse-angled ridge crown, split geometric cloak, deep obsidian face void, and three circular optic dots arranged in an inverted triangle.

| Asset | Path | Usage |
|---|---|---|
| Dark Hero Banner (`1280×714`) | `assets/banner-dark-v2.jpg` | GitHub README (Dark Mode) — *"The Next Agents"* nocturnal monolith fog; X / OG preview |
| Light Hero Banner (`1280×714`) | `assets/banner-light-v2.jpg` | GitHub README (Light Mode) via `<picture>` — pale alabaster mist twin |
| Square Avatar (`512×512`) | `assets/avatar.png` | GitHub org/repo icon, X profile, plugin marketplace |
| Vector Mascot (Dark) | `assets/mascot-dark.svg` | Dark docs headers, stickers, dark UI badges |
| Vector Mascot (Light) | `assets/mascot-light.svg` | Light docs headers, print, light UI badges |

### Clearspace & Minimum Size
- Keep clearspace equal to at least **1× the face-void width** on all sides of the mascot.
- Minimum size for the full mascot is `24×24 px`; for `16×16 px` favicons, use the dark faceted head with the 3 circular Volt optic dots.

---

## 3. Color Palette

High-contrast neutral foundations paired with a single high-visibility brand signal (**Volt** in Dark Mode, **Moss** in Light Mode for WCAG AA/AAA contrast).

| Role | Token | Dark Mode | Light Mode | Usage |
|---|---|---|---|---|
| Canvas | `bg.canvas` | `#09090B` | `#FFFFFF` | Hero banner ground, page canvas |
| Surface | `bg.surface` | `#111114` | `#FAF9F5` | Metric tiles, code blocks, chart frames |
| Stealth Graphite | `surface.graphite` | `#27272E` | `#27272E` | Mascot armor facets |
| Border | `border.hairline` | `#27272A` | `#E4E4E7` | `1px` outlines, dividers, corner brackets |
| Primary Ink | `text.primary` | `#FAF9F5` | `#09090B` | Wordmark, headings, primary figures |
| Secondary Ink | `text.secondary` | `#D4D4D8` | `#3F3F46` | Subtitles, table body, comparator labels |
| Muted Ink | `text.muted` | `#8E8E98` | `#71717A` | Axis labels, metadata, captions |
| **Brand Signal** | `accent.volt` | `#C8FF2E` *(Volt)* | `#4D7C0F` *(Moss)* | Mascot optics, `nonhuman` series, `−18%`/`−23%` KPIs |
| Comparator | `chart.comparator` | `#F97316` | `#EA580C` | Ponytail bars in per-task comparison, context growth |
| Data: Prefix | `chart.prefix` | `#60A5FA` | `#2563EB` | Prefix re-reads, Claude Opus 5.5 accent |
| Data: Output | `chart.output` | `#34D399` | `#059669` | Visible output segment |
| Data: Thinking | `chart.thinking` | `#FBBF24` | `#D97706` | Thinking tokens segment |

> [!IMPORTANT]
> Never set `#C8FF2E` (Volt) text directly on white or light backgrounds. Use `#4D7C0F` (Moss) on light surfaces; Volt dots remain legible in Light Mode only when framed inside the dark face void.

---

## 4. Typography & Geometry

- **Display / Wordmark:** Bold Geometric Sans (`-apple-system`, `Inter`, `Segoe UI`, `Helvetica Neue`), weight `700–800`, tight tracking `-0.04em`.
- **Monospace / Metrics / CLI:** `JetBrains Mono`, `SF Mono`, `ui-monospace`, `Menlo` with tabular numerals for benchmark tables and formulas.
- **Radius & Framing:** `10px` on hero metric tiles, `2.5–3.5px` bar end caps, subtle `90°` corner registration brackets (`┌ ┐ └ ┘`) on banners.

---

## 5. Charts & README Elements

All README charts are rendered programmatically from `results/` via `python3 scripts/charts.py`:
- **Hero KPI Cards (`hero-dark/light.svg`):** Headline `−18%` and `−23%` figures in `accent.volt`, anchored by the 3-dot triangular optic motif.
- **Cost Decomposition (`cost-anatomy-dark/light.svg`):** 4 distinct categorical segments; `nonhuman` row label and savings callout highlighted in `accent.volt`.
- **Per-Task Comparison (`cost-per-task-dark/light.svg`):** `nonhuman` in `accent.volt` paired against Ponytail in high-contrast orange (`#F97316` Dark / `#EA580C` Light) so per-task savings read immediately.
- **Badges:** Flat (`style=flat-square`) dark graphite labels (`#111114`) with Volt/neutral values; maximum 5 badges in the header.

---

## 6. Do & Don't

| Do | Don't |
|---|---|
| Pair every README graphic with `<picture>` Dark + Light sources | Ship dark-only banners that appear as heavy black boxes in Light Mode |
| Keep Volt (`#C8FF2E`) under ~10% of viewport area as a sharp signal | Flood backgrounds or prose with neon green |
| Preserve the faceted stealth-graphite geometry & obtuse ridge crown | Recolor the hooded mascot pure white or exaggerate a tall pointed peak |
| Let pre-registered benchmark numbers lead every headline | Add AI hype buzzwords, glowing brains, or sparkle emojis |
