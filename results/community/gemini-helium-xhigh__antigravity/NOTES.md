# Gemini Helium XHigh on SWE-Bench Pro

<img src="../../../assets/card-helium-dark.svg" width="552" alt="Gemini Helium XHigh at 35% lower estimated cost with 16 of 16 tasks resolved">

[@dongocanh0501](https://github.com/dongocanh0501) contributed [PR #4](https://github.com/nagisanzenin/nonhuman/pull/4). The benchmark used Antigravity CLI 1.6.1 and one run per condition on each of 16 Python tasks across Ansible, Open Library and qutebrowser.

| Condition | Estimated cost relative to baseline | Model calls | Resolved |
|---|---:|---:|---:|
| No skill | 1.000× | 508 | 15/16 |
| Ponytail | 0.767× | 433 | 16/16 |
| nonhuman | 0.648× | 239 | 16/16 |

With nonhuman, estimated cost fell on all 16 tasks versus baseline and on 14 versus Ponytail. Ponytail cost less on h04 and h12. On h01 the baseline passed 46 of 48 required fixes, the only unresolved run. All 16 gold controls passed.

## Interpretation

The contributor assumed $1.50 per million fresh input tokens, $0.075 per million cached input tokens and $7.50 per million output tokens including thinking. These weights come from [the submitted audit](audit.json). Official Helium pricing and actual charges remain unverified.

The community validator gives a 95% bootstrap interval of 0.593–0.699× across tasks. The original PR reports 0.593–0.701× because verify.py draws samples for earlier conditions before nonhuman. Neither interval measures variation across repeat runs. The single difference in solved tasks provides little evidence about solve rates.

## Audit scope

The maintainer prepared [meta.json](meta.json) from the submission. The original CSVs and audit are unchanged. The audit hash for grades_helium.jsonl applies to [grades.jsonl](grades.jsonl), renamed for validation. The call totals reconcile with the run totals. Raw streams, patches and evaluator logs were unavailable for independent review.

The contributor reports network isolation, purged git refs, zero subagent calls and zero discarded attempts. The audit records a quota pause between waves and two commands outside the wrapper. See [audit.json](audit.json) for details.

## Reproduce from the repository root

```sh
d=results/community/gemini-helium-xhigh__antigravity
python3 scripts/validate_submission.py "$d"
python3 scripts/verify.py --runs "$d/billed_runs.csv" --grades "$d/grades.jsonl" --cache-write 1 --tasks
```
