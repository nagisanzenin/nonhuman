# nonhuman design guidelines

Use dark artwork throughout the README, docs and benchmark reports, even on a light GitHub page. The graphite backgrounds and Volt accents tie the cards, terminal replay and charts to the cover. Keep light SVGs available for reuse elsewhere.

## Identity and cover

Write **nonhuman** in lowercase. The wordmark may end in a forward-leaning prime, **nonhuman′**. Preserve the graphite Phantom’s angular hood, split cloak and black face with three circular optics, one above two.

The [2022 × 778 cover](../assets/banner-dark-v3.png) is the only AI-generated artwork in the current README. Use it unchanged for both themes. Keep the figure on the left, the white wordmark on a dark field on the right, and the light behind the hood. Use mist, dark stone and subtle reflections for depth. Keep numbers, charts and descriptive copy outside the artwork.

Edit the [dark](../assets/mascot-dark.svg) and [light](../assets/mascot-light.svg) mascot vectors directly. Allow one face width of clear space. Use the full mascot from 24 px and the optical mark at smaller sizes. The existing PNG avatar is a platform export.

## Palette and type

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
| Comparator | `chart.comparator` | `#F97316` | `#EA580C` | Ponytail squares and intervals, context growth |
| Data: Prefix | `chart.prefix` | `#60A5FA` | `#2563EB` | Prefix re-reads, Claude Opus 5.5 accent |
| Data: Output | `chart.output` | `#34D399` | `#059669` | Visible output segment |
| Data: Thinking | `chart.thinking` | `#FBBF24` | `#D97706` | Thinking tokens segment |

Use Volt on dark surfaces and Moss on light surfaces. Keep the accent sparse. Use the brighter muted tones `#A1A1AA` and `#60606A` for small benchmark labels. Keep labels in a system sans serif, with Menlo or a monospace fallback for numeric columns. Use a 10 px card radius and quiet 1 px dividers.

## Hero cards

<img src="../assets/card-opus-dark.svg" alt="Example Opus cost card with a 1× reference and one dot per task" width="552">

- Keep the headline on the left and the plot on the right. Show resolved tasks and mean calls per run underneath. The arrow runs from no skill to nonhuman.
- The dashed horizontal line is **1×**, the cost of the same task without a skill. Each stem ends at a single observed cost ratio. Place savings below the line in Volt or Moss and equal or higher costs on or above it in the primary ink.
- Keep h01–h16 in order, separated by repository. Share one vertical scale across all models. If a value exceeds the plot, expand the shared range and inspect all cards. Never clip or sort away an overrun.
- Compute the headline from the ratio of **summed** costs, including unsuccessful attempts. Averaging the dots would weight tasks differently.
- Show all six model cards above installation in three rows of two. Keep the benchmark request link in the verification section. Keep them visible on page load. Each card links to its report. Avoid repeating the same numbers in badges.

## README structure

Keep Philosophy, Math and Cost mechanics visible. Explain the next-agent trade-off, then show how repeated reads and retries affect cost. Keep equations editable in GitHub Markdown and link to the full derivation.

In Cost mechanics, show no-skill shares and call statistics, then the three-condition breakdown. Keep the four component colors consistent. A fitted slope describes an association across runs.

Show both benchmark figures inline, with cost by model followed by cost by task. Reserve expandable sections for secondary installation options.

## Scientific figures

| Figure | Encoding |
|---|---|
| Cost by model | Filled circles for nonhuman, hollow orange squares for Ponytail. The vertical dashed reference marks 1×. Whiskers show paired 95% bootstrap intervals over tasks, with 10,000 draws and seed 0. |
| Cost by task | Use the same two shapes. Connect only the two results for the same task. Keep the three repository groups and one horizontal 1× reference per model. |
| Cost breakdown | Preserve all four components, including thinking. Normalize to each model’s own no-skill cost. |

State the sample size, comparison and limits near the chart. Only the Opus protocol was pre-registered. Keep retired synthetic results and security claims out of the README. Link to the [verification commands](BENCHMARKS.md) and [cost model](COST.md) for details.

## Terminal replay

Place the Open Library h09 replay immediately after the six model cards and their reading guide, before Install. Keep the selection rule, the 16-task aggregate and the difference in offline testing visible. Passing the same evaluator tests establishes parity on those tests only.

Keep the two terminals visible throughout. The first comparison counts lines from one file within a larger shell batch. Commands, diffs and output are shortened excerpts from the local Codex h09 logs. Action labels summarize the work. Play them in model-call order with deliberate pauses for reading. Give each terminal its own progress bar. Divide its current call number by that run’s final call count and hold the completed bar full while the other side continues. The bars measure position in the recorded runs. They cannot predict duration or how much work remains on a live task. Show the estimated cost at each call, using cumulative token counts and the benchmark rates. The evaluator result is separate from the agent’s own tests. For reduced motion, put the dark final frame first in the README `<picture>` and use the dark animation as the fallback. Keep the final frame visible when CSS animation is disabled. Use script-free SVG with no external dependencies.

Run `python3 scripts/terminal_replay.py` to regenerate both themes and `python3 scripts/terminal_replay.py --check` to verify them. The generator checks the case selection, prompt hashes, grades, and token totals against the published results. Recheck any change to shell excerpts against the source logs.

## Maintenance for agents

| Change | Edit |
|---|---|
| Model names, task order, pricing weights, themes and source files | [scripts/charts.py](../scripts/charts.py), especially `hero_specs`, `REPO_GROUPS`, `THEME` and `load_dataset` |
| Cards, summary, per-task layout | [scripts/benchmark_figures.py](../scripts/benchmark_figures.py), especially `card`, `cost_shares`, `cost_anatomy`, `summary` and `by_task` |
| Measurements | Published run CSVs and grade JSONL files under [results](../results/). Keep original measurements intact when changing the design. |
| Explanations, links and alt text | [README](../README.md), report pages and this guide |

From the repository root, use Python’s standard library.

```bash
python3 scripts/charts.py
python3 scripts/charts.py --check
```

The first command writes the SVGs. The second checks the expected files without writing. Keep text, dots, intervals and axes as SVG elements. Make durable edits in Python because rebuilding replaces manual edits to chart SVGs. Use the same card files in reports. Older PNG exports and their standalone renderers remain available for historical use.

Before submitting, compare the dark and light SVGs at README width, verify that labels fit and points stay in range, and check the percentages against the published data. Update prose and alt text when results change. Commit the source and both themes together. Embed `*-dark.svg` directly with `<img>` and descriptive alt text. Reserve `<picture>` for reduced motion. Check the dark artwork on both white and dark GitHub backgrounds. No image model, browser or external font is needed to rebuild the charts.
