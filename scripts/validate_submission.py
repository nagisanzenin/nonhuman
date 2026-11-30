"""Validate community benchmark submissions under results/community/. Standard library only.

usage:
  python3 scripts/validate_submission.py results/community/<submission_dir> [--markdown]
  python3 scripts/validate_submission.py --all [--markdown]

Recomputes all costs from raw token columns (never trusts CSV `cost`), checks schema,
paired arms, gold-patch controls (for SWE-Bench Pro), call-level consistency (if
`billed_calls.csv` is included), and computes percentile bootstrap 95% CIs (10,000 resamples, seed 0).
Exits non-zero on any validation error.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import os
import random
import re
import sys
from typing import Any

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMUNITY_DIR = os.path.join(ROOT, "results", "community")
VALID_TRACKS = {"swe-bench-pro", "fixtures"}
VALID_ARMS = {"baseline", "nonhuman", "ponytail"}
HELDOUT_TASKS = [f"h{i:02d}" for i in range(1, 17)]
FIXTURE_LANGS = {"py", "ts", "rs", "c"}
DIR_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,64}__[a-z0-9][a-z0-9._-]{1,48}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
V12_SKILL_SHA256 = "b9cc1de7af4a9443f839134748f564b4df16a676afb1640115b7b654f9b843da"


def _num(val: Any, field: str, errors: list[str], *, min_val: float = 0.0, allow_int: bool = False) -> float:
    try:
        x = float(val)
    except (TypeError, ValueError):
        errors.append(f"{field}: expected number, got {val!r}")
        return 0.0
    if not math.isfinite(x) or x < min_val:
        errors.append(f"{field}: must be finite and >= {min_val}, got {x}")
    if allow_int and abs(x - round(x)) > 1e-9:
        errors.append(f"{field}: expected integer, got {val!r}")
    return x


def _validate_meta(path: str, folder_name: str, errors: list[str], warnings: list[str]) -> dict[str, Any]:
    if not os.path.isfile(path):
        errors.append("missing required file: meta.json")
        return {}
    try:
        meta = json.load(open(path, encoding="utf-8"))
    except Exception as exc:
        errors.append(f"meta.json: invalid JSON ({exc})")
        return {}
    if not isinstance(meta, dict):
        errors.append("meta.json: root must be a JSON object")
        return {}

    if meta.get("schema_version") != 1:
        errors.append("meta.json: schema_version must be 1")

    track = meta.get("track")
    if track not in VALID_TRACKS:
        errors.append(f"meta.json: track must be one of {sorted(VALID_TRACKS)}, got {track!r}")

    for k in ("model", "provider", "harness", "harness_version", "contributor", "skill_version"):
        v = meta.get(k)
        if not isinstance(v, str) or not v.strip() or v.strip().startswith("<"):
            errors.append(f"meta.json: {k} must be a non-empty string")

    d = meta.get("date", "")
    if not isinstance(d, str) or not DATE_RE.match(d):
        errors.append(f"meta.json: date must be YYYY-MM-DD, got {d!r}")
    else:
        try:
            dt.date.fromisoformat(d)
        except ValueError:
            errors.append(f"meta.json: invalid calendar date {d!r}")

    sha = meta.get("skill_sha256", "")
    if not isinstance(sha, str) or not SHA256_RE.match(sha):
        errors.append("meta.json: skill_sha256 must be a 64-char lowercase hex sha256")
    elif sha != V12_SKILL_SHA256:
        warnings.append(f"skill_sha256 differs from nonhuman v1.2.0 ({V12_SKILL_SHA256[:12]}...)")

    pricing = meta.get("pricing")
    if not isinstance(pricing, dict):
        errors.append("meta.json: pricing must be an object")
    else:
        _num(pricing.get("input_per_1m_usd"), "pricing.input_per_1m_usd", errors, min_val=0.0)
        _num(pricing.get("cache_write_weight"), "pricing.cache_write_weight", errors, min_val=0.0)
        _num(pricing.get("cache_read_weight"), "pricing.cache_read_weight", errors, min_val=0.0)
        _num(pricing.get("output_weight"), "pricing.output_weight", errors, min_val=0.0)
        src = pricing.get("source_url", "")
        if not isinstance(src, str) or not src.startswith(("https://", "http://")):
            errors.append("meta.json: pricing.source_url must be an http(s) URL")

    proto = meta.get("protocol")
    if not isinstance(proto, dict):
        errors.append("meta.json: protocol must be an object")
    else:
        for bfield in ("network_disabled", "git_refs_purged", "subagents_disabled"):
            if not isinstance(proto.get(bfield), bool):
                errors.append(f"meta.json: protocol.{bfield} must be boolean")
        if track == "swe-bench-pro":
            if proto.get("network_disabled") is not True:
                errors.append("meta.json: swe-bench-pro requires protocol.network_disabled == true")
            if proto.get("git_refs_purged") is not True:
                errors.append("meta.json: swe-bench-pro requires protocol.git_refs_purged == true (anti-leak guard)")
        _num(proto.get("replicates"), "protocol.replicates", errors, min_val=1.0, allow_int=True)
        if "discarded_runs" not in proto:
            errors.append("meta.json: protocol.discarded_runs must be present (use [] or 'none' if zero)")

    if folder_name != "_dryrun" and not DIR_NAME_RE.match(folder_name):
        warnings.append(f"folder name '{folder_name}' should follow '<model>__<harness>' lowercase slug format")

    return meta


def _row_cost(row: dict[str, float], pricing: dict[str, Any]) -> float:
    return (
        row["in"]
        + float(pricing["cache_write_weight"]) * row["cw"]
        + float(pricing["cache_read_weight"]) * row["cr"]
        + float(pricing["output_weight"]) * row["out"]
    )


def _load_runs(path: str, key_col: str, pricing: dict[str, Any], errors: list[str]) -> dict[tuple[str, str, str], dict[str, float]]:
    if not os.path.isfile(path):
        errors.append("missing required file: billed_runs.csv")
        return {}
    runs: dict[tuple[str, str, str], dict[str, float]] = {}
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        cols = set(reader.fieldnames or [])
        req = {key_col, "arm", "run", "calls", "in", "cw", "cr", "out"}
        missing = sorted(req - cols)
        if missing:
            errors.append(f"billed_runs.csv: missing required columns {missing}")
            return {}
        for idx, r in enumerate(reader, start=2):
            unit = (r.get(key_col) or "").strip()
            arm = (r.get("arm") or "").strip()
            run_id = (r.get("run") or "").strip()
            if arm not in VALID_ARMS:
                errors.append(f"billed_runs.csv:{idx}: invalid arm {arm!r}")
                continue
            if not unit or not run_id:
                errors.append(f"billed_runs.csv:{idx}: empty {key_col} or run")
                continue
            rec = {
                "calls": _num(r.get("calls"), f"billed_runs.csv:{idx}.calls", errors, min_val=1.0),
                "in": _num(r.get("in"), f"billed_runs.csv:{idx}.in", errors, min_val=0.0),
                "cw": _num(r.get("cw"), f"billed_runs.csv:{idx}.cw", errors, min_val=0.0),
                "cr": _num(r.get("cr"), f"billed_runs.csv:{idx}.cr", errors, min_val=0.0),
                "out": _num(r.get("out"), f"billed_runs.csv:{idx}.out", errors, min_val=0.0),
            }
            if "think" in cols and (r.get("think") or "").strip() != "":
                rec["think"] = _num(r.get("think"), f"billed_runs.csv:{idx}.think", errors, min_val=0.0)
                if rec["think"] > rec["out"] + 1e-6:
                    errors.append(f"billed_runs.csv:{idx}: think ({rec['think']}) exceeds out ({rec['out']}); out must include thinking")
            rec["cost"] = _row_cost(rec, pricing)
            k = (unit, arm, run_id)
            if k in runs:
                errors.append(f"billed_runs.csv:{idx}: duplicate row for ({unit}, {arm}, run={run_id})")
            runs[k] = rec
    return runs


def _check_calls_consistency(
    calls_path: str,
    key_col: str,
    runs: dict[tuple[str, str, str], dict[str, float]],
    errors: list[str],
) -> bool:
    if not os.path.isfile(calls_path):
        return False
    agg: dict[tuple[str, str, str], dict[str, float]] = {}
    with open(calls_path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        cols = set(reader.fieldnames or [])
        req = {key_col, "arm", "run", "call", "in", "cw", "cr", "out"}
        missing = sorted(req - cols)
        if missing:
            errors.append(f"billed_calls.csv: missing required columns {missing}")
            return False
        for idx, r in enumerate(reader, start=2):
            k = ((r.get(key_col) or "").strip(), (r.get("arm") or "").strip(), (r.get("run") or "").strip())
            bucket = agg.setdefault(k, {"calls": 0.0, "in": 0.0, "cw": 0.0, "cr": 0.0, "out": 0.0})
            bucket["calls"] += 1.0
            for field in ("in", "cw", "cr", "out"):
                bucket[field] += _num(r.get(field), f"billed_calls.csv:{idx}.{field}", errors, min_val=0.0)

    for k, rec in runs.items():
        if k not in agg:
            errors.append(f"billed_calls.csv: missing call logs for run {k}")
            continue
        for field in ("calls", "in", "cw", "cr", "out"):
            if abs(agg[k][field] - rec[field]) > 1e-3:
                errors.append(
                    f"billed_calls.csv mismatch for {k}.{field}: sum(calls)={agg[k][field]} vs billed_runs={rec[field]}"
                )
    return True


def _bootstrap_ci(units: list[str], cost_fn, arm: str) -> tuple[float, float, float]:
    def ratio(sample: list[str]) -> float:
        base = sum(cost_fn(u, "baseline") for u in sample)
        return sum(cost_fn(u, arm) for u in sample) / base if base > 0 else float("nan")

    point = ratio(units)
    rng = random.Random(0)
    boots = sorted(ratio(rng.choices(units, k=len(units))) for _ in range(10000))
    return point, boots[250], boots[9749]


def validate_submission(sub_dir: str) -> dict[str, Any]:
    folder_name = os.path.basename(os.path.abspath(sub_dir))
    errors: list[str] = []
    warnings: list[str] = []

    meta = _validate_meta(os.path.join(sub_dir, "meta.json"), folder_name, errors, warnings)
    if errors:
        return {"folder": folder_name, "ok": False, "errors": errors, "warnings": warnings, "meta": meta}

    track = meta["track"]
    pricing = meta["pricing"]
    key_col = "task" if track == "swe-bench-pro" else "lang"
    runs = _load_runs(os.path.join(sub_dir, "billed_runs.csv"), key_col, pricing, errors)
    call_verified = _check_calls_consistency(os.path.join(sub_dir, "billed_calls.csv"), key_col, runs, errors)
    if not call_verified:
        warnings.append("billed_calls.csv not included (per-call 4-term accounting audit skipped)")

    summary: dict[str, Any] = {
        "folder": folder_name,
        "meta": meta,
        "call_verified": call_verified,
        "warnings": warnings,
        "errors": errors,
    }

    if track == "swe-bench-pro":
        grades_path = os.path.join(sub_dir, "grades.jsonl")
        if not os.path.isfile(grades_path):
            errors.append("missing required file: grades.jsonl")
            summary["ok"] = False
            return summary
        grades: dict[tuple[str, str], dict[str, Any]] = {}
        with open(grades_path, encoding="utf-8") as f:
            for idx, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    g = json.loads(line)
                except Exception as exc:
                    errors.append(f"grades.jsonl:{idx}: invalid JSON ({exc})")
                    continue
                if "excluded" in g:
                    continue
                t, a = g.get("task"), g.get("arm")
                if t not in HELDOUT_TASKS:
                    warnings.append(f"grades.jsonl:{idx}: task {t!r} outside h01..h16 held-out split (ignored)")
                    continue
                if a not in VALID_ARMS | {"gold"}:
                    errors.append(f"grades.jsonl:{idx}: invalid arm {a!r}")
                    continue
                if not isinstance(g.get("resolved"), bool):
                    errors.append(f"grades.jsonl:{idx}: resolved must be boolean")
                    continue
                grades[(t, a)] = g

        # Group runs by (task, arm)
        by_ta: dict[tuple[str, str], list[dict[str, float]]] = {}
        for (t, a, _), rec in runs.items():
            if t in HELDOUT_TASKS:
                by_ta.setdefault((t, a), []).append(rec)

        has_pt = any(a == "ponytail" for _, a in by_ta)
        arms = ["baseline", "ponytail", "nonhuman"] if has_pt else ["baseline", "nonhuman"]

        valid_tasks = [
            t for t in HELDOUT_TASKS
            if grades.get((t, "gold"), {}).get("resolved")
            and all((t, a) in grades and len(by_ta.get((t, a), [])) >= 1 for a in arms)
        ]
        if not valid_tasks:
            errors.append("no held-out task (h01..h16) has a passing gold control and paired baseline+nonhuman runs")
            summary["ok"] = False
            return summary

        if len(valid_tasks) < 16:
            warnings.append(f"partial held-out coverage: {len(valid_tasks)}/16 tasks")

        def mean_cost(t: str, a: str) -> float:
            L = by_ta[(t, a)]
            return sum(x["cost"] for x in L) / len(L)

        def mean_calls(t: str, a: str) -> float:
            L = by_ta[(t, a)]
            return sum(x["calls"] for x in L) / len(L)

        nh_ratio, nh_lo, nh_hi = _bootstrap_ci(valid_tasks, mean_cost, "nonhuman")
        base_calls = sum(mean_calls(t, "baseline") for t in valid_tasks) / len(valid_tasks)
        nh_calls = sum(mean_calls(t, "nonhuman") for t in valid_tasks) / len(valid_tasks)
        base_res = sum(bool(grades[(t, "baseline")]["resolved"]) for t in valid_tasks)
        nh_res = sum(bool(grades[(t, "nonhuman")]["resolved"]) for t in valid_tasks)
        cheaper = sum(mean_cost(t, "nonhuman") < mean_cost(t, "baseline") for t in valid_tasks)
        W = sum(bool(grades[(t, "nonhuman")]["resolved"]) and not grades[(t, "baseline")]["resolved"] for t in valid_tasks)
        L = sum(not grades[(t, "nonhuman")]["resolved"] and bool(grades[(t, "baseline")]["resolved"]) for t in valid_tasks)

        tier = "Tier 2 (Full 16/16 + Call Audit)" if (len(valid_tasks) == 16 and call_verified) else (
            "Tier 2 (Full 16/16)" if len(valid_tasks) == 16 else f"Tier 3 (Partial {len(valid_tasks)}/16)"
        )
        in_price = float(pricing["input_per_1m_usd"])
        base_usd = sum(mean_cost(t, "baseline") for t in valid_tasks) * in_price / 1e6
        nh_usd = sum(mean_cost(t, "nonhuman") for t in valid_tasks) * in_price / 1e6

        summary.update({
            "ok": len(errors) == 0,
            "tier": tier,
            "n_units": len(valid_tasks),
            "total_units": 16,
            "arms": arms,
            "nh_ratio": nh_ratio,
            "nh_ci": (nh_lo, nh_hi),
            "base_calls": base_calls,
            "nh_calls": nh_calls,
            "base_resolved": base_res,
            "nh_resolved": nh_res,
            "cheaper": cheaper,
            "W": W,
            "L": L,
            "base_usd": base_usd,
            "nh_usd": nh_usd,
        })
        if has_pt:
            pt_ratio, pt_lo, pt_hi = _bootstrap_ci(valid_tasks, mean_cost, "ponytail")
            summary["pt_ratio"] = pt_ratio
            summary["pt_ci"] = (pt_lo, pt_hi)
            summary["pt_resolved"] = sum(bool(grades[(t, "ponytail")]["resolved"]) for t in valid_tasks)

    else:  # fixtures track
        qpath = os.path.join(sub_dir, "quality.json")
        if not os.path.isfile(qpath):
            errors.append("missing required file: quality.json")
            summary["ok"] = False
            return summary
        try:
            qdata = json.load(open(qpath, encoding="utf-8"))
        except Exception as exc:
            errors.append(f"quality.json: invalid JSON ({exc})")
            summary["ok"] = False
            return summary
        if not isinstance(qdata, list) or not qdata:
            errors.append("quality.json: expected non-empty JSON list of per-run records")
            summary["ok"] = False
            return summary

        by_lr: dict[tuple[str, str], dict[str, dict[str, float]]] = {}
        for (lang, arm, run_id), rec in runs.items():
            if lang not in FIXTURE_LANGS:
                errors.append(f"billed_runs.csv: invalid fixture lang {lang!r} (expected one of {sorted(FIXTURE_LANGS)})")
                continue
            by_lr.setdefault((lang, run_id), {})[arm] = rec

        paired_keys = sorted(k for k, d in by_lr.items() if "baseline" in d and "nonhuman" in d)
        if not paired_keys:
            errors.append("no paired (lang, run) rows with both baseline and nonhuman")
            summary["ok"] = False
            return summary

        unit_ids = [f"{lang}#r{rid}" for lang, rid in paired_keys]
        unit_map = {f"{lang}#r{rid}": by_lr[(lang, rid)] for lang, rid in paired_keys}

        nh_ratio, nh_lo, nh_hi = _bootstrap_ci(unit_ids, lambda u, a: unit_map[u][a]["cost"], "nonhuman")
        base_calls = sum(unit_map[u]["baseline"]["calls"] for u in unit_ids) / len(unit_ids)
        nh_calls = sum(unit_map[u]["nonhuman"]["calls"] for u in unit_ids) / len(unit_ids)
        cheaper = sum(unit_map[u]["nonhuman"]["cost"] < unit_map[u]["baseline"]["cost"] for u in unit_ids)

        # Tally security & functional test pass counts from quality.json if fields are present
        sec = {"baseline": [0, 0], "nonhuman": [0, 0]}
        func = {"baseline": [0, 0], "nonhuman": [0, 0]}
        for row in qdata:
            arm = row.get("arm")
            if arm not in ("baseline", "nonhuman"):
                continue
            for key, bucket in (("security_passed", sec), ("functional_passed", func)):
                tot_key = key.replace("_passed", "_total")
                if key in row and tot_key in row:
                    bucket[arm][0] += int(row[key])
                    bucket[arm][1] += int(row[tot_key])
            # Also support repo's native quality.json format (sec_pass/sec_total or tasks list)
            if "sec_pass" in row and "sec_total" in row:
                sec[arm][0] += int(row["sec_pass"])
                sec[arm][1] += int(row["sec_total"])
            if "func_pass" in row and "func_total" in row:
                func[arm][0] += int(row["func_pass"])
                func[arm][1] += int(row["func_total"])

        in_price = float(pricing["input_per_1m_usd"])
        base_usd = sum(unit_map[u]["baseline"]["cost"] for u in unit_ids) * in_price / 1e6
        nh_usd = sum(unit_map[u]["nonhuman"]["cost"] for u in unit_ids) * in_price / 1e6

        summary.update({
            "ok": len(errors) == 0,
            "tier": "Tier 3 (Fixtures + Call Audit)" if call_verified else "Tier 3 (Fixtures)",
            "n_units": len(unit_ids),
            "total_units": 12,
            "arms": ["baseline", "nonhuman"],
            "nh_ratio": nh_ratio,
            "nh_ci": (nh_lo, nh_hi),
            "base_calls": base_calls,
            "nh_calls": nh_calls,
            "cheaper": cheaper,
            "sec": sec,
            "func": func,
            "base_usd": base_usd,
            "nh_usd": nh_usd,
        })

    return summary


def format_markdown(results: list[dict[str, Any]]) -> str:
    lines = ["## Community Benchmark Validation Summary", ""]
    if not results:
        lines.append("_No community submissions found under `results/community/` yet._")
        return "\n".join(lines)

    lines.append("| Submission | Model | Harness | Track | Cost vs No Skill (95% CI) | Calls / Run | Quality / Resolved | Status |")
    lines.append("|---|---|---|---|---:|---:|---|---|")
    for r in results:
        m = r.get("meta", {})
        folder = r["folder"]
        model = m.get("model", "—")
        harness = m.get("harness", "—")
        track = m.get("track", "—")
        if not r["ok"]:
            lines.append(f"| `{folder}` | {model} | {harness} | `{track}` | — | — | — | FAIL ({len(r['errors'])} errors) |")
            continue
        lo, hi = r["nh_ci"]
        delta = (r["nh_ratio"] - 1.0) * 100.0
        cost_str = f"**`{r['nh_ratio']:.3f}×`** (`{delta:+.1f}%`, CI `{lo:.3f}–{hi:.3f}`)"
        calls_str = f"`{r['base_calls']:.1f} → {r['nh_calls']:.1f}`"
        if track == "swe-bench-pro":
            qual = f"`{r['nh_resolved']}/{r['n_units']}` vs `{r['base_resolved']}/{r['n_units']}` (`W{r['W']}/L{r['L']}`)"
        else:
            s_nh = r["sec"]["nonhuman"]
            qual = f"sec `{s_nh[0]}/{s_nh[1]}`" if s_nh[1] else f"`{r['n_units']}` paired runs"
        lines.append(f"| `{folder}` | {model} | {harness} | `{track}` | {cost_str} | {calls_str} | {qual} | PASS · {r['tier']} |")

    for r in results:
        if r["errors"] or r["warnings"]:
            lines.append("")
            lines.append(f"### `{r['folder']}` details")
            for e in r["errors"]:
                lines.append(f"- **ERROR:** {e}")
            for w in r["warnings"]:
                lines.append(f"- **WARN:** {w}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", help="Submission directories to validate")
    ap.add_argument("--all", action="store_true", help="Validate all directories in results/community/ (excluding _template)")
    ap.add_argument("--markdown", action="store_true", help="Print GitHub-flavored Markdown summary table")
    args = ap.parse_args()

    targets: list[str] = list(args.paths)
    if args.all:
        if os.path.isdir(COMMUNITY_DIR):
            for name in sorted(os.listdir(COMMUNITY_DIR)):
                full = os.path.join(COMMUNITY_DIR, name)
                if os.path.isdir(full) and not name.startswith("_") and not name.startswith("."):
                    targets.append(full)

    if not targets:
        if args.all:
            if args.markdown:
                print(format_markdown([]))
            else:
                print("OK: no community submissions under results/community/ yet.")
            return 0
        ap.error("provide one or more submission paths, or pass --all")

    results = [validate_submission(t) for t in targets]
    if args.markdown:
        print(format_markdown(results))
    else:
        for r in results:
            status = "PASS" if r["ok"] else "FAIL"
            print(f"[{status}] {r['folder']}")
            if r["ok"]:
                lo, hi = r["nh_ci"]
                print(
                    f"  {r['meta']['model']} ({r['meta']['harness']}) · {r['tier']} · "
                    f"cost {r['nh_ratio']:.3f}× ({lo:.3f}–{hi:.3f}) · "
                    f"calls {r['base_calls']:.1f}->{r['nh_calls']:.1f} · "
                    f"cheaper {r['cheaper']}/{r['n_units']}"
                )
            for w in r["warnings"]:
                print(f"  WARN:  {w}")
            for e in r["errors"]:
                print(f"  ERROR: {e}")

    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
