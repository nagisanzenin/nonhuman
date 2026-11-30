# Benchmark Notes — `<model>` (`<harness>`)

## Setup & Exact Command
- **Model:** `<exact model identifier and reasoning/thinking setting>`
- **Harness:** `<harness name, version, and exact invocation command>`
- **Skill activation:** `<how nonhuman was enabled/disabled between arms; note prefix token delta if measured>`
- **Host / Docker:** `<OS, CPU arch, timeout per run>`

## Protocol & Integrity Checks
- [ ] Containers ran with `--network none`
- [ ] `/tests` and `/workspace` removed; post-base git refs purged (`git for-each-ref | wc -l == 0`)
- [ ] Gold-patch controls graded and resolved (`16/16` for Track A)
- [ ] Subagent spawning disabled (or disclosed below)

## Discarded / Re-run Attempts
List every timeout, rate-limit, or crash that was discarded and re-run (write `None` if zero):
- `None`

## Observations (Wins & Failure Modes)
- Any tasks where `nonhuman` lost or regressed?
- Any harness-specific quirks (e.g., duplicate rule loading, prompt caching differences)?
