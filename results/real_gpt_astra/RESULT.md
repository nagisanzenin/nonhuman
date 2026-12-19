# GPT-6.3 Astra High on the 16 held-out SWE-Bench Pro tasks

<img alt="GPT-6.3 Astra High Benchmark · Cost relative to no skill on 16 tasks" src="../../assets/card-astra-dark.svg" width="552">

Fifth model (`gpt-6.3-astra`, `reasoning_effort = high`), third harness (Codex CLI `0.178.0-alpha.5`), same 16 held-out Python tasks (`h01`–`h16`), same `nonhuman` v1.2 rules (`rules/AGENTS.md`, `sha256 0d1915ea…0471`), same Ponytail comparator (`sha256 44ea9e95…2ab1`), same local patched SWE-Bench Pro evaluator. Not pre-registered; this is a cross-model and cross-harness generalisation check.

**Official OpenAI Standard list prices for `gpt-6.3-astra` (short/base context `<= 272k` input tokens, checked `2026-12-17` at [developers.openai.com/api/docs/models/gpt-6.3-astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra)):** `$8.00` / 1M fresh input (`1×`), `$0.40` / 1M cached input (`0.05×`, 95% off), `$40.00` / 1M output including reasoning (`5×`). Max observed context across all 901 calls was `79,421` tokens (`< 272k`), so 100% of calls fall in the base tier. Codex CLI reported `cw = 0` on all calls; actual API spend was `$0.00` via ChatGPT Plus.

## 1. Real repositories (`h01`–`h16`, SWE-Bench Pro)

| 16 tasks, `gpt-6.3-astra` (`high`), n=1 per arm | no skill | Ponytail | nonhuman v1.2 |
|---|---|---|---|
| billed cost at OpenAI Standard list prices (95% CI over tasks) | 1.000× | 0.970× (0.893–1.069) | **0.580× (0.491–0.681)** |
| implied API cost across 16 tasks (`$8 / $0.40 / $40` per 1M) | $15.69 ($0.98/task) | $15.21 ($0.95/task) | **$9.10 ($0.57/task)** |
| model calls per run | 20.6 | 19.2 | **16.5** (`−19.8%`) |
| thinking tokens per run | 2.1k | 2.2k | **1.4k** (`−31.7%`) |
| resolved (hidden `FAIL_TO_PASS` + `PASS_TO_PASS`) | 14/16 | 14/16 | **15/16** |
| discordant pairs vs no skill | — | W0 / L0 | **W1 / L0** *(won `h01`)* |
| cheaper than no skill on | — | 10/16 | **15/16** |

- **Head-to-head `nonhuman` vs Ponytail:** **0.598× (0.516–0.699)** (`−40.2%`), cheaper on **14/16** tasks, and **`+1` more task resolved** (`15/16` vs `14/16`, `W1 / L0`).
- **Resolve breakdown:** `nonhuman` was the only arm to resolve `h01` (`48/48` `f2p`, vs `47/48` baseline and `45/48` Ponytail); all three arms missed `h02` and resolved all remaining 14 tasks (`h03`–`h16`), including the `h10` stress test (`nonhuman 0.526×`, `12` vs `14` calls).
- **By repository:** `ansible/ansible` (n=6) Ponytail `1.004×` (`4/6` cheaper, `4/6` resolved) / **nonhuman `0.654×`** (`6/6` cheaper, **`5/6` resolved** vs `4/6` base); `internetarchive/openlibrary` (n=6) Ponytail `0.933×` (`4/6` cheaper, `6/6` resolved) / **nonhuman `0.466×`** (`6/6` cheaper, `6/6` resolved); `qutebrowser/qutebrowser` (n=4) Ponytail `0.991×` (`2/4` cheaper, `4/4` resolved) / **nonhuman `0.710×`** (`3/4` cheaper, `4/4` resolved).
- **Gold control:** resolved on **16/16** tasks (`0` reasoning calls consumed by gold).
- **Where the bill goes on GPT-6.3 Astra High (no skill mean: 122.6k base-input units = $0.98/run):** context growth is `53.7%` (`65.9k`), visible output `25.9%` (`31.7k`), prefix re-reads `11.9%` (`14.6k`), and thinking `8.4%` (`10.3k`). Because Ponytail targets prose brevity without curbing tool-output bloat or round-trips, its context growth barely moved (`65.9k → 64.1k`, `−2.7%`, overall `0.970×`). By contrast, `nonhuman` cut calls by `−19.8%` (`20.6 → 16.5`), shrinking context growth by **`−56.1%`** (`65.9k → 28.9k`), fresh input by `−48.7%` (`44.5k → 22.8k`), cache reads by `−48.5%` (`0.72M → 0.37M`), and output+thinking by `−29.2%` (`8.4k → 6.0k`). Across all 48 runs, `corr(N, C) = 0.76` with regression slope `≈ 5.5k` units/call (`5.3%` of mean).
- **Verify independently from the published CSV/JSONL:**
  ```bash
  python3 scripts/verify.py --runs results/real_gpt_astra/billed_runs.csv --grades results/real_gpt_astra/grades_astra.jsonl --cache-write 1.25 --cache-read 0.05 --output-weight 5 --tasks
  ```

### Per-task breakdown (`h01`–`h16`, OpenAI Standard list prices `1 / 0.05 cr / 5 out`)

| task | repo | no skill (k · calls) | Ponytail (k · calls · ratio) | nonhuman (k · calls · ratio) | resolved (`base / pt / nh / gold`) |
|---|---|---:|---:|---:|---|
| h01 | ansible | 167.8 · 21 | 137.4 · 16 · 0.819× | **96.8 · 13 · 0.577×** | no / no / **yes** / yes |
| h02 | ansible | 121.6 · 21 | 111.5 · 18 · 0.917× | **85.9 · 23 · 0.707×** | no / no / no / yes |
| h03 | ansible | 73.5 · 18 | **48.1 · 10 · 0.654×** | 53.6 · 21 · 0.729× | yes / yes / yes / yes |
| h04 | ansible | 122.1 · 19 | 183.6 · 28 · 1.503× | **88.4 · 18 · 0.724×** | yes / yes / yes / yes |
| h05 | ansible | 175.5 · 26 | 183.5 · 26 · 1.046× | **110.9 · 21 · 0.632×** | yes / yes / yes / yes |
| h06 | ansible | 54.7 · 10 | 53.7 · 10 · 0.982× | **32.2 · 7 · 0.588×** | yes / yes / yes / yes |
| h07 | openlibrary | 137.6 · 23 | 120.8 · 19 · 0.878× | **64.2 · 14 · 0.467×** | yes / yes / yes / yes |
| h08 | openlibrary | 171.6 · 22 | 182.6 · 21 · 1.064× | **99.2 · 13 · 0.578×** | yes / yes / yes / yes |
| h09 | openlibrary | 219.1 · 37 | 184.1 · 32 · 0.840× | **57.9 · 16 · 0.264×** | yes / yes / yes / yes |
| h10 | openlibrary | 64.9 · 14 | 64.5 · 12 · 0.994× | **34.1 · 12 · 0.526×** | yes / yes / yes / yes |
| h11 | openlibrary | 101.7 · 18 | 102.5 · 20 · 1.008× | **45.8 · 10 · 0.450×** | yes / yes / yes / yes |
| h12 | openlibrary | 185.4 · 24 | 166.6 · 23 · 0.898× | **108.9 · 16 · 0.587×** | yes / yes / yes / yes |
| h13 | qutebrowser | 149.1 · 29 | 129.2 · 25 · 0.867× | **74.2 · 16 · 0.498×** | yes / yes / yes / yes |
| h14 | qutebrowser | 72.5 · 15 | **72.3 · 15 · 0.998×** | 91.4 · 38 · 1.260× | yes / yes / yes / yes |
| h15 | qutebrowser | 60.1 · 12 | 67.5 · 13 · 1.123× | **42.4 · 12 · 0.706×** | yes / yes / yes / yes |
| h16 | qutebrowser | 83.8 · 20 | 93.3 · 20 · 1.113× | **51.6 · 14 · 0.616×** | yes / yes / yes / yes |

## 2. Harness, Exceptions & Independent Audit

Full machine-readable metadata, SHA-256 checksums, prompt hashes, and per-run flags are published in [`audit.json`](audit.json).

- **Harness & arm isolation:** Codex CLI `0.178.0-alpha.5` (`gpt-6.3-astra`, `reasoning_effort = high`) executed each run in its own offline `--platform linux/amd64 --network none` Docker container. All three arms received byte-identical `PROMPT.md` per task (SHA-256 verified in `audit.json`). Skills were loaded via isolated local `AGENTS.md` files, producing exact zero-jitter Turn-1 `ctx0` deltas on `16/16` tasks: **`+644` tokens** for `nonhuman` (`rules/AGENTS.md`, `sha256 0d1915ea…0471`) and **`+716` tokens** for `ponytail` (`sha256 44ea9e95…2ab1`).
- **Execution waves & wall time:** Pilot `h06` ran all three arms and is included once per arm; remaining tasks ran `baseline` and `nonhuman` first, followed by the `ponytail` wave across ChatGPT Plus quota windows. Wall times across waves (`wall_seconds` in `billed_runs.csv`) are therefore **not** a controlled latency comparison and are omitted from headline comparisons.
- **Token definitions & deduplication:** Per OpenAI/Codex accounting, `ctx` is total input including cache (`in + cr`), `in` is fresh uncached input (`input_tokens − cached_input_tokens`), `cr` is `cached_input_tokens`, `cw = 0` (no cache-write bucket reported by CLI), and `out` includes `think` (`reasoning_output_tokens`). When Codex CLI re-emitted an identical consecutive token snapshot, it was counted once after verifying response ID and cumulative totals (`repeated_token_snapshots == 1` on `h14 nonhuman`; `0` on all other 47 runs).
- **Discarded runs (`5` total, recorded in `audit.json`):** `h02 nonhuman` (2× local disk guard before completion), `h04 nonhuman` (quota), `h13 baseline` (quota), and `h11 ponytail` (quota). Every completed task-arm pair appears exactly once, including unresolved runs (`h01` base/pt, `h02` all arms).
- **`h07` vendor submodule exception:** Main repository refs were purged (`0` refs) before every run, but on `h07` `baseline` and `nonhuman` two vendor submodules retained refs (their relative paths were repaired during baseline patch collection and near the start of the `nonhuman` run; `0` vendor history queries were observed). Subsequent OpenLibrary preparations purged submodule refs as well.
- **Public test-file filtering:** Following the reference SWE-Bench Pro harness, edits to public test files overlapping hidden `test_patch` paths were stripped prior to grading (`43` of 48 runs had public test paths recorded in `excluded_public` in `audit.json`). We therefore do not claim raw agent diffs never edited public test files.
- **Independent audit:** Re-parsing all 48 runs (`901` calls) and `64` grades confirmed `0` token mismatches between `billed_calls.csv` and `billed_runs.csv` (`0.00%` parity), `0` subagent calls, `0` host file calls, `0` binary diffs, and `16/16` passing `gold` controls. Results cover 16 Python tasks (`n = 1`/arm) and should not be extrapolated to arbitrary non-Python repositories without further testing.
