# Community Benchmarks

Maintainer-funded runs currently cover **Claude Opus 5.5** *(Claude Code · pre-registered)*, **Gemini 4 Neon XHigh** *(Antigravity CLI · generalisation)*, **Gemini 4 Hydrogen XHigh** *(Antigravity CLI · cross-tier)*, **DeepSeek V4.1 Flash-1214** *(Claude Code · generalisation)*, and **GPT-6.3 Astra High** *(Codex CLI · cross-harness)*.

This leaderboard collects **community-contributed, CI-validated evaluations** of `nonhuman` on additional models and coding harnesses. CI runs `python3 scripts/validate_submission.py` on submitted token counts, pricing weights and gold controls. Each entry documents its pricing source and any estimates.

> Want to contribute a run? Read [`CONTRIBUTING.md`](../../CONTRIBUTING.md) and [claim a Model × Harness pair](../../issues/new?template=claim_benchmark.yml) before spending API credits. **Negative and mixed results are welcome and published equally.**

---

## Community Leaderboard

### Track A — Real Repositories (`h01`–`h16`, SWE-Bench Pro)

| Model | Harness | Coverage | Cost vs No Skill (95% CI) | Calls / Run | Resolved (`nh` vs `base`) | Audit Tier | Contributor |
|---|---|---|---|---:|---|---|---|
| [Gemini Helium XHigh](gemini-helium-xhigh__antigravity/NOTES.md) | Antigravity CLI 1.6.1 | 16/16 | 0.648× (0.593–0.699), estimated pricing | 31.8 → 14.9 | 16 vs 15 | Tier 2 + Call Audit | [@dongocanh0501](https://github.com/nagisanzenin/nonhuman/pull/4) |

### Track B — Controlled Security Fixtures (`py`, `ts`, `rs`, `c`)

| Model | Harness | Paired Runs | Cost vs No Skill (95% CI) | Calls / Run | Security Tests | Audit Tier | Contributor |
|---|---|---|---|---:|---|---|---|
| _Awaiting first PR — [claim a run!](../../issues/new?template=claim_benchmark.yml)_ | — | — | — | — | — | — | — |

---

## High-Priority Unclaimed Matrix

These combinations are the most requested by users. Open a [Claim Issue](../../issues/new?template=claim_benchmark.yml) to take one so contributors do not duplicate API spend:

| Model | Harness | Suggested Track | Status |
|---|---|---|---|
| **Claude Sonnet 4.5 / 4.6** | Claude Code | Track A (`h01`–`h16`) | Unclaimed |
| **GPT-6.3 Astra High** | Codex CLI | Track A (`h01`–`h16`) | Completed *(Tier 1)* |
| **Gemini 3 / 4 Flash** | Gemini CLI or Antigravity | Track A or Track B | Unclaimed |
| **DeepSeek V3 / V4** | OpenCode or Claude Code proxy | Track A (`h01`–`h16`) | Unclaimed |
| **Qwen3 Coder** | Cline / OpenCode / Aider | Track A or Track B | Unclaimed |
| **Any Frontier Model** | Cursor / Windsurf / Copilot / Kiro | Track B (Fixtures) | Unclaimed |

---

## Audit Tiers

- **Tier 1 (Maintainer):** Pre-registered or full-stream audited runs in `results/real/`, `results/real_gemini_neon/`, `results/real_gemini_hydrogen/`, `results/real_deepseek_1214/`, and `results/real_gpt_astra/`.
- **Tier 2 (Community Verified):** All 16 held-out SWE-Bench Pro tasks (`h01`–`h16`), `16/16` passing gold controls, `network_disabled: true`, `git_refs_purged: true`, validated by CI. Adding `billed_calls.csv` with `0.00%` sum parity earns the **Call Audit** tag.
- **Tier 3 (Community Partial / Fixtures):** Partial held-out subset (`<16` tasks) or Track B controlled security fixtures (`py`, `ts`, `rs`, `c`).

## Submitting a New Entry

```bash
cp -r results/community/_template results/community/<model-slug>__<harness-slug>
# Populate meta.json, billed_runs.csv, and grades.jsonl (or quality.json)
python3 scripts/validate_submission.py results/community/<model-slug>__<harness-slug> --markdown
```
