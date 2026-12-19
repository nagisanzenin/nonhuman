# Gemini 4 Hydrogen XHigh on the 16 held-out SWE-Bench Pro tasks

<img alt="Gemini 4 Hydrogen XHigh Benchmark · Cost relative to no skill on 16 tasks" src="../../assets/card-hydrogen-dark.svg" width="552">

Fourth model (`gemini-4-hydrogen-xhigh`), second harness (Antigravity CLI `1.5.30`), same 16 held-out tasks (`h01`–`h16`), same `nonhuman` v1.2.0 skill text, same Ponytail comparator (`sha256 3868c7aa…f379`), same official SWE-Bench Pro evaluator. Not pre-registered; this is a cross-tier generalisation check comparing Google's fast-tier reasoning model against flagship Gemini 4 Neon XHigh on the identical harness and task split.

**Official Gemini 4 Hydrogen list prices (flat across 1M context, implicit caching only):** `$1.50` / 1M input (`1×`), `$0.075` / 1M cached input (`0.05×`, 95% off, no cache-write fee), `$7.50` / 1M output including thinking (`5×`). Same relative pricing weights (`1 / 0.05 cr / 5 out`) as Gemini 4 Neon and Claude Opus 5.5, at half Neon's list price.

## 1. Real repositories (`h01`–`h16`, SWE-Bench Pro)

| 16 tasks, `gemini-4-hydrogen-xhigh`, n=1 per arm | no skill | Ponytail | nonhuman v1.2 |
|---|---|---|---|
| billed cost at Gemini 4 Hydrogen list prices (95% CI over tasks) | 1.000× | 0.839× (0.765–0.912) | **0.707× (0.645–0.770)** |
| implied API cost across 16 tasks (`$1.50 / $0.075 / $7.50` per 1M) | $13.87 ($0.87/task) | $11.64 ($0.73/task) | **$9.81 ($0.61/task)** |
| model calls per run | 24.6 | 23.6 | **17.1** (`−30.3%`) |
| thinking tokens per run | 41.3k | 33.9k | **33.2k** (`−19.5%`) |
| wall time per run | 3.80m | 3.25m | **3.03m** (`−20.3%`) |
| resolved (hidden `FAIL_TO_PASS` + `PASS_TO_PASS`) | 16/16 | 16/16 | **16/16** |
| discordant pairs vs no skill | — | W0 / L0 | **W0 / L0** |
| cheaper than no skill on | — | 14/16 | **16/16** |

- **Head-to-head `nonhuman` vs Ponytail:** **0.843× (0.792–0.897)** (`nonhuman` is cheaper than Ponytail on **15/16** tasks; only `h14` was lower on Ponytail at `0.807×` vs `0.927×`).
- **By repository:** `ansible/ansible` (n=6) Ponytail `0.825×` (`6/6`) / **nonhuman `0.706×`** (`6/6`); `internetarchive/openlibrary` (n=6) Ponytail `0.821×` (`4/6`) / **nonhuman `0.685×`** (`6/6`); `qutebrowser/qutebrowser` (n=4) Ponytail `0.911×` (`4/4`) / **nonhuman `0.761×`** (`4/4`).
- **Comparison against Gemini 4 Neon XHigh (same harness & task split):** Hydrogen matched Neon's perfect **`16/16`** resolve rate across all three arms while running **`4.6×` faster** (`3.03m` vs `13.8m` per `nonhuman` run) and **`3.3×` cheaper** (`$9.81` vs `$32.32` across 16 `nonhuman` tasks), with an even larger relative `nonhuman` saving (`−29.3%` vs `−23.4%`).
- **Gold control:** resolved on **16/16** tasks. All 48 runs ended cleanly (`SUCCESS`, 0 turn-cap/timeout/quota hits).
- **`h10` stress test:** on Nov 25 DeepSeek V4.1 Flash, both `nonhuman` and Ponytail lost `h10` reproducibly (`0/3` vs `2/3` for no skill). On Gemini 4 Hydrogen XHigh, all three arms resolved `h10` cleanly (`7/7` `f2p`, `10/10` `p2p`), with `nonhuman` cutting cost to `0.929×` (`17` vs `23` calls).
- **Where the bill goes on Gemini 4 Hydrogen XHigh (no skill mean: 577.8k base-input units = $0.87/run):** context growth is `45.1%` (`260.7k`), thinking `35.7%` (`206.4k`), visible output `12.3%` (`71.1k`), and prefix re-reads `6.8%` (`39.5k`). `nonhuman` cuts calls by `-30.3%` (`24.6 → 17.1`), shrinking context growth by `-45.3%` (`260.7k → 142.6k`), fresh input by `-40.1%` (`214.3k → 128.4k`), cache reads by `-40.5%` (`1.72M → 1.02M`), and thinking+visible output by `-17.4%` (`55.5k → 45.8k`). Across all 48 runs, `corr(N, C) = 0.66` with regression slope `≈ 21.4k` units/call (`4.4%` of mean).
- **Verify independently from the published CSV/JSONL:**
  ```bash
  python3 scripts/verify.py --runs results/real_gemini_hydrogen/billed_runs.csv --grades results/real_gemini_hydrogen/grades_hydrogen.jsonl --cache-write 1.0 --cache-read 0.05 --output-weight 5.0 --tasks
  ```

### Per-task breakdown (`h01`–`h16`, Gemini 4 Hydrogen list prices `1 / 0.05 cr / 5 out`)

| task | repo | no skill (k · calls) | Ponytail (k · calls · ratio) | nonhuman (k · calls · ratio) | resolved (`base / pt / nh / gold`) |
|---|---|---:|---:|---:|---|
| h01 | ansible | 676.5 · 23 | 541.4 · 22 · 0.800× | **493.7 · 13 · 0.730×** | yes / yes / yes / yes |
| h02 | ansible | 543.8 · 32 | 478.9 · 34 · 0.881× | **461.5 · 23 · 0.849×** | yes / yes / yes / yes |
| h03 | ansible | 326.9 · 15 | 316.8 · 15 · 0.969× | **254.4 · 10 · 0.778×** | yes / yes / yes / yes |
| h04 | ansible | 902.7 · 33 | 824.7 · 26 · 0.914× | **652.8 · 18 · 0.723×** | yes / yes / yes / yes |
| h05 | ansible | 809.2 · 30 | 510.0 · 27 · 0.630× | **486.5 · 20 · 0.601×** | yes / yes / yes / yes |
| h06 | ansible | 295.0 · 17 | 258.7 · 21 · 0.877× | **160.5 · 9 · 0.544×** | yes / yes / yes / yes |
| h07 | openlibrary | 751.4 · 29 | 412.2 · 19 · 0.549× | **348.1 · 15 · 0.463×** | yes / yes / yes / yes |
| h08 | openlibrary | 633.9 · 17 | 661.5 · 24 · 1.044× | **504.8 · 17 · 0.796×** | yes / yes / yes / yes |
| h09 | openlibrary | 871.1 · 31 | 637.3 · 23 · 0.732× | **513.9 · 19 · 0.590×** | yes / yes / yes / yes |
| h10 | openlibrary | 319.4 · 23 | 326.3 · 21 · 1.022× | **296.6 · 17 · 0.929×** | yes / yes / yes / yes |
| h11 | openlibrary | 511.7 · 26 | 493.4 · 25 · 0.964× | **336.8 · 16 · 0.658×** | yes / yes / yes / yes |
| h12 | openlibrary | 881.2 · 26 | 729.6 · 31 · 0.828× | **719.3 · 24 · 0.816×** | yes / yes / yes / yes |
| h13 | qutebrowser | 624.7 · 23 | 570.9 · 24 · 0.914× | **449.5 · 20 · 0.720×** | yes / yes / yes / yes |
| h14 | qutebrowser | 293.8 · 15 | **237.0 · 17 · 0.807×** | 272.3 · 18 · 0.927× | yes / yes / yes / yes |
| h15 | qutebrowser | 457.6 · 26 | 418.1 · 23 · 0.914× | **300.4 · 14 · 0.656×** | yes / yes / yes / yes |
| h16 | qutebrowser | 345.4 · 27 | 341.6 · 25 · 0.989× | **287.8 · 21 · 0.833×** | yes / yes / yes / yes |

## 2. Harness, Independent Audit, and `ctx0` Sensitivity Check

- **Harness:** Antigravity CLI `1.5.30` (`agy -p ... --model gemini-4-hydrogen-xhigh --output-format stream-json --dangerously-skip-permissions --print-timeout 2700s`). Each SWE-Bench Pro run executed in its own `--network none` `linux/amd64` Docker container via a shell wrapper `x`. Subagent invocations were disabled in the prompt (`0` subagent calls verified across all 48 streams).
- **Git history purge:** before every run, `/tests` and `/workspace` were removed, all git refs were deleted (`git for-each-ref | wc -l == 0`), and unreachable objects were pruned (`git gc --prune=now`).
- **Arm activation & dual-file rule overhead:** `nonhuman` was installed as a real Antigravity plugin (`agy plugin install`, v1.2.0) and toggled cleanly between plugin-OFF (`baseline`, `ponytail`) and plugin-ON (`nonhuman`) waves with zero cross-arm concurrency. As on Neon, Antigravity loaded both `rules/AGENTS.md` and `rules/GEMINI.md`, adding a median **`+1,468` tokens** to turn-1 `ctx0` vs Ponytail's **`+717` tokens** (`nonhuman` beat both arms while carrying ~2× the rule prefix overhead).
- **`h09`–`h11` hub prefix shift (disclosed & sensitivity-checked):** On 13 of 16 tasks (`h01`–`h08`, `h12`–`h16`), `ctx0` deltas were exact (`ponytail +711..+723` tok, `nonhuman +1,455..+1,476` tok). During the first 6-way concurrent hub wave (`h09`–`h11`), the Antigravity hub briefly injected a `~+4.4k` extra system-prefix block on 4 runs (`h09 baseline`, `h10 ponytail`, `h11 baseline`, `h11 ponytail`) and `+1.56k` on `h10 nonhuman` (`0` skill leakage — both arms remained strictly isolated). Two sensitivity checks confirm the headline result is unaffected:
  1. **Exact prefix-shift subtraction across all 16 tasks:** subtracting `shift × (1 + 0.05(N − 1))` from the 5 affected runs yields **`0.709× (0.648–0.770)`** (`nh/pt = 0.844×`, `pt/base = 0.839×`) vs `0.707×` unadjusted (`+0.002×`).
  2. **Strict `n = 13` exact-`ctx0` subset (excluding `h09`–`h11` entirely):** **`0.715× (0.645–0.781)`** (`nh/pt = 0.856× (0.799–0.915)`, `pt/base = 0.835×`).
- **Discarded attempts:** **0** (all 48 runs finished cleanly on the first attempt with `status == SUCCESS`, `0` timeouts, `0` quota hits).
- **Independent raw-stream & patch audit:** all 48 raw `.stream.jsonl` logs and 48 `.diff` patches were re-parsed from scratch: `0` token mismatches between streams, `billed_calls.csv`, and `billed_runs.csv` (`0.00%` sum parity across all 1,045 model calls); `0` subagent calls; `0` host file tool calls; `0` leak flags; `0` edits to hidden `test_patch` files; `0` binary diffs; and `16/16` passing `gold_r0` controls.
