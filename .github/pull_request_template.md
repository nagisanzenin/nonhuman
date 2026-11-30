## Summary
<!-- Describe what this PR adds or changes. If submitting benchmark data, link the Claim Issue if you opened one. -->

- **Type:** [ ] Community benchmark data · [ ] New harness rules/parser · [ ] Fix / Docs
- **Claim issue (optional):** #

---

## Community Benchmark Checklist *(fill out for data PRs)*

- **Model & Provider:**
- **Harness & Version:**
- **Track:** [ ] Track A: SWE-Bench Pro (`h01`–`h16`) · [ ] Track B: Controlled Fixtures (`py/ts/rs/c`)
- **Submission directory:** `results/community/<model>__<harness>/`

### Protocol & Verification
- [ ] `meta.json` cites official list pricing (`source_url`) and exact `skill_sha256`
- [ ] `baseline` and `nonhuman` ran with identical model, thinking budget, timeout, and harness flags
- [ ] Track A only: `--network none`, git history purged (`refs == 0`), and `gold` control resolved
- [ ] All discarded / crashed / timed-out attempts are disclosed in `meta.json` and `NOTES.md`
- [ ] Local validation passed:
  ```bash
  python3 scripts/validate_submission.py results/community/<model>__<harness> --markdown
  ```
- [ ] Added summary row to `results/community/README.md` (without editing maintainer results in `results/real*`)

### Validator Output
<!-- Paste output of `python3 scripts/validate_submission.py <dir> --markdown` here -->
