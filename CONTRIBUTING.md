# Contributing Benchmark Data to `nonhuman`

We are an **indie dev team** — so far we have only been able to fund full held-out runs on **Claude Opus 5.5** *(Claude Code)* and **Gemini 4 Neon XHigh** *(Antigravity CLI)*, plus an earlier **DeepSeek V4.1 Flash** check.

We would love community PRs evaluating `nonhuman` across other models (**Claude Sonnet, GPT-5 / Codex, Qwen Coder, DeepSeek, Llama, GLM, etc.**) and coding harnesses (**Codex CLI, Gemini CLI, Cursor, Windsurf, Cline, OpenCode, Amp, Goose, Aider, etc.**).

> [!IMPORTANT]
> **Negative and neutral results are just as valuable as wins.**
> For example, our earlier DeepSeek V4.1 Flash check showed cost savings (`0.84×`) with a reproducible loss on `h10` (`0/3` vs `2/3`). Publishing honest regressions helps everyone know exactly where `nonhuman` works and where it should be turned off.

---

## Choose a Track

Pick the track that fits your time and API budget:

| Track | Scope | Typical API Cost | Audit Tier |
|---|---|---:|---|
| **Track A: SWE-Bench Pro *(primary)*** | Held-out Python split (`h01`–`h16`, 16 tasks), paired `baseline` vs `nonhuman` (`ponytail` optional), official evaluator + gold control | ~$15–$50 | **Tier 2** *(Full 16/16 + `billed_calls.csv`)* |
| **Track B: Controlled Fixtures *(fast)*** | 4 services (`py`, `ts`, `rs`, `c`, 23 tasks), `n = 3` replicates, hidden security + functional tests via `bench/prep.py` & `bench/score.py` | ~$5–$15 | **Tier 3** *(Fixtures)* |

Maintainer pre-registered benchmarks remain in `results/real/` and `results/real_gemini_neon/`. All community submissions live under `results/community/` and are displayed clearly with their audit tier in [`results/community/README.md`](results/community/README.md).

---

## Step-by-Step PR Workflow

### 1. Claim a Model × Harness pair first
Open a [**Claim a Benchmark Run** issue](../../issues/new?template=claim_benchmark.yml) before spending API credits so two contributors do not duplicate the same run. Check the [Unclaimed Matrix](results/community/README.md#high-priority-unclaimed-matrix) first.

### 2. Run the benchmark cleanly (Protocol Guardrails)
Follow [`bench/real/README.md`](bench/real/README.md) (Track A) or [`bench/`](bench/) (Track B), observing four strict anti-bias rules:

1. **Exact skill text:** Test `skills/nonhuman/SKILL.md` v1.2.0 (`sha256: b9cc1de7af4a9443f839134748f564b4df16a676afb1640115b7b654f9b843da`) — or document the exact `rules/` file and hash loaded by your harness.
2. **Zero leakage (Track A):** Run inside `--network none` containers, remove `/tests` and `/workspace`, and **purge all post-base git refs** (`git for-each-ref | wc -l == 0`, `git gc --prune=now`) before the agent starts.
3. **Paired arms, same settings:** Keep model version, temperature, thinking/reasoning effort, timeout, and harness flags identical between `baseline` and `nonhuman`. Do not run arms concurrently against shared mutable caches if your harness shares state.
4. **No cherry-picking:** Report every attempted task and disclose all discarded runs (timeouts, quota resets, infra crashes) in `meta.json` and `NOTES.md`.

### 3. Prepare your submission folder
Copy the starter template:

```bash
cp -r results/community/_template results/community/<model-slug>__<harness-slug>
# Example: results/community/claude-sonnet-4.5__claude-code
# Example: results/community/gpt-5.2-codex__codex-cli
```

Required files inside your submission directory:

| File | Required? | Purpose |
|---|---|---|
| `meta.json` | **Yes** | Model, harness, exact official pricing weights (`source_url`), skill sha256, protocol flags, discarded runs |
| `billed_runs.csv` | **Yes** | One row per run (`task`/`lang`, `arm`, `run`, `calls`, `in`, `cw`, `cr`, `out`, optional `think`) |
| `grades.jsonl` | **Yes (Track A)** | Official evaluator output for `baseline`, `nonhuman`, optional `ponytail`, and `gold` control |
| `quality.json` | **Yes (Track B)** | Hidden functional & security test counts per run |
| `billed_calls.csv` | *Recommended* | Per-call token breakdown; unlocks **Call Audit** badge and 4-term cost decomposition |
| `NOTES.md` | *Recommended* | Harness command, exact prefix overhead, discarded runs, and qualitative observations |

> **Keep PRs lightweight:** Do not commit raw multi-megabyte `.stream.jsonl` logs or Docker artifacts into git. You may link to an external gist/release archive in `NOTES.md` if you want to share raw streams.

### 4. Validate locally before opening the PR
Run the zero-dependency validator (the exact same script GitHub Actions runs on your PR):

```bash
python3 scripts/validate_submission.py results/community/<model-slug>__<harness-slug> --markdown
```

The validator independently recomputes every cost from raw token columns (`in`, `cw`, `cr`, `out`) using the pricing weights in `meta.json` — never trusting pre-computed `cost` columns — checks paired arms, gold controls, call-sum parity (if `billed_calls.csv` is present), and outputs a 10,000-resample bootstrap 95% CI table.

### 5. Open your PR
1. Add your submission directory under `results/community/<model-slug>__<harness-slug>/`.
2. Add your row to the table in [`results/community/README.md`](results/community/README.md) (copy directly from `--markdown` output).
3. **Do not modify** `results/real/`, `results/real_gemini_neon/`, or maintainer README tables in a community data PR.
4. Fill out the PR checklist — GitHub Actions CI will automatically validate your submission and post the recomputed table to the workflow summary.

---

## Non-Data Contributions

PRs for **new harness rule files** (`rules/`), **transcript parsers** (`bench/real/` helpers for Codex CLI, Gemini CLI, OpenCode, Cline, Cursor, etc.), and **evaluator fixes** are also very welcome — just keep changes minimal and tested.
