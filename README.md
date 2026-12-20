<p align="center">
  <img src="assets/banner-dark-v3.png" alt="nonhuman — agent-first coding mode" width="100%">
</p>

**nonhuman helps coding agents use fewer tokens.** The skill tells agents to batch tool calls, read only relevant code and keep replies short while preserving tests and safety checks.

Across six models, nonhuman reduced estimated token costs by **18–42%** on 16 Python tasks from SWE-Bench Pro. Three models solved the same number of tasks as before. Three solved one more each.

[Terminal replay](#terminal-replay) · [Install](#install) · [Philosophy](#philosophy) · [Math](#math) · [Cost mechanics](#cost-mechanics) · [Benchmarks](#benchmarks) · [Verify the results](#verify-the-results)

<p align="center">
  <a href="results/real/README.md"><img alt="Claude Opus 5.5 · 18% lower cost, 16 of 16 resolved" src="assets/card-opus-dark.svg" width="48.8%"></a>
  <a href="results/real_gemini_neon/RESULT.md"><img alt="Gemini 4 Neon XHigh · 23% lower cost, 16 of 16 resolved" src="assets/card-neon-dark.svg" width="48.8%"></a>
  <br>
  <a href="results/real_gemini_hydrogen/RESULT.md"><img alt="Gemini 4 Hydrogen XHigh · 29% lower cost, 16 of 16 resolved" src="assets/card-hydrogen-dark.svg" width="48.8%"></a>
  <a href="results/real_deepseek_1214/RESULT.md"><img alt="DeepSeek V4.1 Flash-1214 · 30% lower cost, 13 of 16 resolved" src="assets/card-deepseek-dark.svg" width="48.8%"></a>
  <br>
  <a href="results/community/gemini-helium-xhigh__antigravity/NOTES.md"><img alt="Gemini Helium XHigh · community estimate of 35% lower cost, 16 of 16 resolved" src="assets/card-helium-dark.svg" width="48.8%"></a>
  <a href="results/real_gpt_astra/RESULT.md"><img alt="GPT-6.3 Astra High · 42% lower cost, 15 of 16 resolved" src="assets/card-astra-dark.svg" width="48.8%"></a>
</p>

Each dot is one task. Dots below the dashed line cost less with nonhuman. The percentage compares totals across all 16 tasks. [Helium](results/community/gemini-helium-xhigh__antigravity/NOTES.md) uses prices estimated by the contributor.

<a id="terminal-replay"></a>

## Open Library h09 · Both runs passed 8/8 grading tests

Estimated API cost fell **73.6%**, the largest percentage drop in 96 matched pairs. Across all 16 GPT-6.3 Astra High tasks, it fell **42%**.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/h09-still-dark.svg">
  <img src="assets/h09-replay-dark.svg" alt="Open Library h09. A file lookup returned 320 lines with head and 2 with grep. Baseline used 37 calls ($1.75 estimated), nonhuman used 16 ($0.46). Both passed 8 evaluator tests." width="100%">
</picture>

Both runs hit network errors. Only the baseline reran the suite offline, skipping two modules.

[Run details](results/real_gpt_astra/RESULT.md) · [Token log](results/real_gpt_astra/billed_calls.csv) · [Grades](results/real_gpt_astra/grades_astra.jsonl)

## Install

Choose one method for your coding agent.

**Claude Code**

```bash
claude plugin marketplace add nagisanzenin/nonhuman
claude plugin install nonhuman@nonhuman
```

**Codex and other agents that read AGENTS.md**

Copy [rules/AGENTS.md](rules/AGENTS.md) to the root of your project. If you already have an `AGENTS.md`, merge the instructions with your existing rules.

**Antigravity**

```bash
agy plugin install https://github.com/nagisanzenin/nonhuman
```

<details>
<summary>Gemini CLI, Cursor, Windsurf, Cline, Copilot and Kiro</summary>

For Gemini CLI, run `gemini extensions install https://github.com/nagisanzenin/nonhuman`.

For editors, copy the linked file to the path shown in your project.

| Editor | Project path |
|---|---|
| Cursor | [`.cursor/rules/nonhuman.mdc`](rules/cursor/nonhuman.mdc) |
| Windsurf | [`.windsurf/rules/nonhuman.md`](rules/windsurf/nonhuman.md) |
| Cline | [`.clinerules/nonhuman.md`](rules/cline/nonhuman.md) |
| GitHub Copilot | [`.github/copilot-instructions.md`](rules/copilot/copilot-instructions.md) |
| Kiro | [`.kiro/steering/nonhuman.md`](rules/kiro/nonhuman.md) |

</details>

## Philosophy

**Write for the next agent.** When one agent hands a change to another, the next agent needs the exact interface, the constraints and a way to check the result. Every extra page of output can become input on later calls.

The goal is to minimize **cost per correct, secure result**. For a failing test, keep the assertion and the relevant stack frames. Read the implementation and its callers together, make a focused change, then run the affected tests and the full suite. Preserve validation, permission checks and error handling.

The trade-off is less narration and fewer comments. If your team needs a design rationale or a detailed handoff, ask for it explicitly.

[Read the skill](skills/nonhuman/SKILL.md) · [Known failure modes](FAILURE_MODES.md)

## Math

**Why fewer calls matter.** Suppose a run makes $N \ge 2$ model calls and adds $g$ tokens after each call except the last. If the context only grows, each addition is written to the cache once. Later calls read it again. The number of tokens re-read from these additions is

$$
R = g \sum_{j=0}^{N-2} j = g\,\frac{(N-1)(N-2)}{2}
$$

With 1,000 new tokens per turn, five calls re-read 6,000 tokens. Four calls re-read 3,000. This halves the repeated reads in this example. The full bill also includes the initial instructions, cache writes, output and reasoning.

**Why success matters.** If independent attempts have the same success probability $p > 0$ and mean cost $\mathbb{E}[C]$, the expected cost of retrying until success is

$$
\mathbb{E}[C_{\text{solved}}] = \frac{\mathbb{E}[C]}{p}
$$

A cheaper attempt can cost more overall if it fails often enough. The benchmark records one attempt per condition, so we report cost and solved tasks separately.

[Full cost equation and breakdown](docs/COST.md) · [Lean proofs](proofs/README.md) · [Body of science](docs/SCIENCE.md)

## Cost mechanics

We convert token counts into the cost of an equivalent number of fresh input tokens. Each model has its own weights for cache writes, cache reads and output.

$$
C = I + w_c W + r_c R_{\text{all}} + w_o(O + H)
$$

Here $I$ counts fresh input, $W$ cache writes and $R_{\text{all}}$ all cache reads, including the initial prompt. $O$ counts visible output and $H$ counts reasoning tokens. If a provider includes reasoning in its output total, we count it only once.

The figures group input costs by origin. **Prefix** covers the starting instructions and their reuse. **Context growth** covers material added later, such as tool results and earlier replies.

Without a skill, visible output accounted for only **11–26%** of the bill. On Gemini Neon, for example, reasoning accounted for 47% and growing context for another 38%.

<img src="assets/math-summary-dark.svg" alt="Baseline cost shares across six models. Calls and cost were positively correlated across 48 runs per model, with Pearson r from 0.58 to 0.91." width="100%">

**What changed with nonhuman?** On Neon, average calls fell from 28.2 to 20.6. The cost of growing context fell by 33%, while visible output cost fell by 13%. The overall reduction was 23%. Harder tasks can require more calls and more reasoning, so the correlations above do not isolate the effect of removing one call.

<img src="assets/cost-anatomy-dark.svg" alt="Mean cost per run by component for no skill, Ponytail and nonhuman. All six models used fewer calls and spent less on context growth with nonhuman than without a skill." width="100%">

## Benchmarks

All six evaluations used the same **16 held-out Python tasks** from the SWE-Bench Pro hard split. Each task ran once without a skill, once with [Ponytail](bench/arms/ponytail.SKILL.md) (another coding skill) and once with nonhuman v1.2. That gives 288 runs across six models.

<img src="assets/benchmarks-summary-dark.svg" alt="Cost change and tasks resolved with nonhuman versus no skill. Opus −18%, Neon −23% and Hydrogen −29% each resolved 16 of 16 in both conditions. DeepSeek −30% went from 12 to 13. Helium −35% went from 15 to 16. Astra −42% went from 14 to 15." width="100%">

**Reading the chart.** At 0.82×, Opus spent 18% less than it did without a skill. Cost includes unsuccessful runs and uses the pricing weights documented for each model. A resolved task passed the evaluator’s required tests. The 95% intervals show how the cost ratio varies when resampling tasks.

With nonhuman, **92 of 96** model–task pairs cost less than the baseline. The largest increase was on qutebrowser task h14, where Astra cost 26% more.

<img src="assets/cost-per-task-dark.svg" alt="Cost by task. nonhuman exceeded the baseline on Opus h06, DeepSeek h04 and h07, and Astra h14." width="100%">

[Claude Opus 5.5](results/real/README.md) · [Gemini 4 Neon](results/real_gemini_neon/RESULT.md) · [Gemini 4 Hydrogen](results/real_gemini_hydrogen/RESULT.md) · [DeepSeek V4.1 Flash](results/real_deepseek_1214/RESULT.md) · [GPT-6.3 Astra](results/real_gpt_astra/RESULT.md)

**Limits.** These tasks come from just three repositories (Ansible, Open Library and qutebrowser). One run per condition cannot measure run-to-run variation or establish that small differences in solve rate will persist. Only the [Opus evaluation](results/real/PREREG.md) was pre-registered.

**Community benchmark.** [@dongocanh0501](https://github.com/nagisanzenin/nonhuman/pull/4) contributed the [Helium results](results/community/gemini-helium-xhigh__antigravity/NOTES.md). Model calls fell from 508 to 239, and estimated cost fell **35.2%**. The only difference in solved tasks was h01, where the baseline passed 46 of 48 required tests and nonhuman passed all 48. [Community leaderboard](results/community/README.md)

## Verify the results

From the repository root, recompute the Opus results from the published token counts and grades using Python’s standard library.

```bash
python3 scripts/verify.py --tasks
```

[Check all six models](docs/BENCHMARKS.md) · [Run the benchmark](bench/real/README.md) · [Contribute results](CONTRIBUTING.md) · [Request a model](https://github.com/nagisanzenin/nonhuman/issues/new?template=request_benchmark.yml)

[MITNC-1.0](LICENSE) · [Design guidelines](docs/BRAND.md)

### License scope

[MITNC-1.0](LICENSE) applies to work owned by nagisanzenin. Other contributors retain their existing terms. See [third-party notices](THIRD-PARTY-NOTICES.md).
