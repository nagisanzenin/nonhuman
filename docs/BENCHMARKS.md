# Reproduce the six model comparisons

Run the commands below from the repository root. Only Python’s standard library is needed. Add `--tasks` to inspect individual results. These commands use the stored runs and grades and make no model calls.

The [task manifest](../results/real/task_ids.json) maps h01–h06 to Ansible, h07–h12 to Open Library and h13–h16 to qutebrowser. The [evaluation harness](../bench/real/README.md) runs in offline containers. The [patched evaluator](../bench/real/EVALUATOR_PATCH.md) passed the reference patch for all 16 tasks on every model.

For each model, the verifier sums weighted input, cache writes, cache reads and output, including thinking. It divides that sum by the same model’s total without a skill. It resamples the 16 paired tasks 10,000 times with seed 0 to estimate a 95% percentile interval. This measures uncertainty over tasks, with one observed run per condition.

Only the [Opus protocol](../results/real/PREREG.md) was registered in advance. The verifier also prints its thresholds for the other models as a reference. Helium uses contributor estimates. The other reports use list-price equivalents. See the [Astra audit](../results/real_gpt_astra/audit.json) for subscription accounting, discarded attempts and harness exceptions.

## [Claude Opus 5.5](../results/real/README.md)

```bash
python3 scripts/verify.py
```

## [Gemini 4 Neon XHigh](../results/real_gemini_neon/RESULT.md)

```bash
python3 scripts/verify.py --runs results/real_gemini_neon/billed_runs.csv --grades results/real_gemini_neon/grades_neon.jsonl
```

## [Gemini 4 Hydrogen XHigh](../results/real_gemini_hydrogen/RESULT.md)

```bash
python3 scripts/verify.py --runs results/real_gemini_hydrogen/billed_runs.csv --grades results/real_gemini_hydrogen/grades_hydrogen.jsonl --cache-write 1.0 --cache-read 0.05 --output-weight 5.0
```

## [DeepSeek V4.1 Flash-1214](../results/real_deepseek_1214/RESULT.md)

```bash
python3 scripts/verify.py --runs results/real_deepseek_1214/billed_runs.csv --grades results/real_deepseek_1214/grades_ds_1214.jsonl --cache-write 1.0 --cache-read 0.02 --output-weight 4.0
```

## [Gemini Helium XHigh](../results/community/gemini-helium-xhigh__antigravity/NOTES.md)

This community submission uses estimated prices. The charts use the same bootstrap sequence as `verify.py`. The community validator draws a separate sample sequence, which changes the upper confidence limit from 0.701× to 0.699×.

```bash
d=results/community/gemini-helium-xhigh__antigravity
python3 scripts/verify.py --runs "$d/billed_runs.csv" --grades "$d/grades.jsonl" --cache-write 1
python3 scripts/validate_submission.py "$d"
```

## [GPT-6.3 Astra High](../results/real_gpt_astra/RESULT.md)

```bash
python3 scripts/verify.py --runs results/real_gpt_astra/billed_runs.csv --grades results/real_gpt_astra/grades_astra.jsonl --cache-write 1.25 --cache-read 0.05 --output-weight 5
```
