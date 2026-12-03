"""Experiments that run a matrix PoC on each label's variant (harness: poc).

bench.sh runs the PoC named by `poc:` once per label, in that label's variant
image, and keeps each run under results/<label>/poc/run-<n>/ (result.json and
transcript.json, as for any PoC run). The experiment's `questions` are scored
as a scripted case's: a question passes when every PoC check it lists (a scene
of the defect) fails, and those checks are its facts. `normal_checks` are PoC
checks of what the tools should still do; they must hold on every label.
Check numbers count the PoC's `expect` entries from 1.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml


def _latest_run(label_dir: Path) -> Path | None:
    runs = [p for p in (label_dir / "poc").glob("run-*") if (p / "result.json").is_file()]
    return max(runs, key=lambda p: int(p.name.split("-", 1)[1]), default=None)


def _holds(ok: list[bool], n: int) -> bool:
    """Whether PoC check *n* (counted from 1) holds."""
    return 0 < n <= len(ok) and ok[n - 1]


def _transcript_calls(run: Path) -> list[dict]:
    f = run / "transcript.json"
    if not f.is_file():
        return []
    t = json.loads(f.read_text(encoding="utf-8"))
    attempts = t.get("attempts") or []
    runs = attempts[-1].get("runs") if attempts else []
    steps = runs[-1].get("steps") if runs else []
    return [s for s in steps or [] if s.get("call")]


def score(experiment_yaml: Path, results: Path) -> dict:
    """Each label's latest run: questions passed, facts found, tool calls, normal checks."""
    exp = yaml.safe_load(experiment_yaml.read_text(encoding="utf-8"))
    questions = exp.get("questions") or []
    normal = sorted(exp.get("normal_checks") or [])
    labels: dict[str, dict | None] = {}
    for label, variant in (exp.get("variants") or {}).items():
        run = _latest_run(results / label)
        if run is None:
            labels[label] = None
            continue
        r = json.loads((run / "result.json").read_text(encoding="utf-8"))
        ok = [bool(c.get("ok", c.get("passed"))) for c in r.get("checks") or []]
        passed = facts = total = 0
        for q in questions:
            gone = sum(1 for n in q.get("checks") or [] if not _holds(ok, n))
            facts += gone
            total += len(q.get("checks") or [])
            passed += bool(q.get("checks")) and gone == len(q["checks"])
        calls = _transcript_calls(run)
        labels[label] = {
            "variant": variant,
            "run": run.name,
            "questions": f"{passed}/{len(questions)}",
            "facts": f"{facts}/{total}",
            "tool_calls": len(calls),
            "tool_errors": sum(1 for s in calls if (s.get("response") or {}).get("is_error")),
            "normal_failed": [n for n in normal if not _holds(ok, n)],
        }
    return {"experiment": exp, "labels": labels}


def write_summary(experiment_yaml: Path, results: Path) -> Path:
    """Write results/summary.md in the form of a scripted experiment's."""
    s = score(experiment_yaml, results)
    lines = [
        f"# {experiment_yaml.parent.name}",
        "",
        "Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.",
        "",
        "| label | variant | questions | facts | tool calls | tool errors |",
        "|---|---|---|---|---|---|",
    ]
    for label, v in s["labels"].items():
        if v:
            lines.append(
                f"| {label} | {v['variant']} | {v['questions']} | {v['facts']} | {v['tool_calls']} | {v['tool_errors']} |"
            )
    out = results / "summary.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def check(experiment_yaml: Path, results: Path) -> list[str]:
    """Compare each label with scripted_expect, and fail on a normal check that fails; empty means all matched."""
    s = score(experiment_yaml, results)
    expected = s["experiment"].get("scripted_expect") or {}
    if not expected:
        return [f"{experiment_yaml}: no scripted_expect"]
    problems = []
    for label, want in expected.items():
        got = s["labels"].get(label)
        if got is None:
            problems.append(f"{label}: no PoC run")
            continue
        for key, value in want.items():
            if str(got.get(key)) != str(value):
                problems.append(f"{label}: {key} {got.get(key)}, expected {value}")
    for label, got in s["labels"].items():
        if got and got["normal_failed"]:
            problems.append(f"{label}: normal checks fail: {got['normal_failed']}")
    return problems
