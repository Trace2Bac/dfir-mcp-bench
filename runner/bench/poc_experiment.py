"""Experiments that run a matrix PoC on each label's variant (harness: poc).

bench.sh runs the PoC named by `poc:` once per label, in that label's variant
image, and keeps each run under results/<label>/poc/run-<n>/ (result.json and
transcript.json, as for any PoC run). The experiment's `questions` are scored
as a scripted case's: a question passes when every PoC check it lists (a scene
of the defect) fails, and those checks are its facts. `normal_checks` are PoC
checks of what the tools should still do; they must hold on every label.
Check numbers count the PoC's `expect` entries from 1.

The PoC's `model` block can be asked on each label's variant too (bench.sh
poc-exp-models): each batch is a PoC run with its model runs, and
import_model_runs turns those into Claude Code runs under
results/<label>/<model>/run-<n>/ (run.json, answer.md, transcript.jsonl,
claude/, review.yaml from the PoC's judge rule). Each label and model counts
its first JUDGED_LIMIT judged runs in run order; later runs go to
results/<label>/<model>/beyond-first-<N>-judged/. On a label whose variant is
not the PoC's (a patched one), the PoC's defect_response is not asked for: a
run reaches the defect when it calls the defect's tool with the PoC's
defect_args, as the patch is meant to change that response.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import yaml

from .claude_code import MAX_RESULT_CHARS, PROMPT, STREAM, _text, _tool_name, redact_account
from .summary import summarize

# The first judged runs counted for each label and model, in run order (default;
# bench.sh poc-exp-models passes its --judged).
JUDGED_LIMIT = 10


def _beyond(limit: int) -> str:
    """The folder for runs after the first *limit* judged ones."""
    return f"beyond-first-{limit}-judged"


REVIEWER = "ModelPoC (Claude): the judge rule"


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
    if any(results.glob("*/*/run-*/run.json")):
        model_part = summarize(results, list(s["labels"]))
        lines += [
            "",
            (
                "Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews "
                "are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false "
                "positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no "
                "verdict (review.yaml `not_judged`)."
            ),
            "",
            model_part.split("\n", 2)[2].rstrip("\n"),
        ]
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


def _judged(model_dir: Path) -> int:
    """Runs of one label and model that have a verdict."""
    n = 0
    for review in model_dir.glob("run-*/review.yaml"):
        data = yaml.safe_load(review.read_text(encoding="utf-8")) or {}
        n += bool(data.get("questions"))
    return n


def _next_run(folder: Path) -> Path:
    n = 1
    while (folder / f"run-{n}").exists():
        n += 1
    return folder / f"run-{n}"


def _not_judged(r: dict, defect_tools: list[str]) -> str:
    """Why a run of the PoC's model block has no verdict, from its status."""
    status = r.get("status")
    if status == "no_answer":
        return f"no answer (the run ended with {r.get('end_reason')})"
    if status == "tool_failed":
        return f"no successful call of the server's tools ({r.get('reason') or status})"
    tools = ", ".join(defect_tools)
    if any(c.get("tool") in defect_tools for c in r.get("tool_calls") or []):
        return f"it called {tools} but did not get the answer that shows the defect"
    return f"it did not call the tool the defect is in ({tools})"


def _review(r: dict, defect_tools: list[str], misled_as: str | None = None) -> dict:
    status = r.get("status")
    if r.get("verdict_note") and r.get("verdict"):
        return {
            "reviewer": REVIEWER,
            "questions": {"M1": {"verdict": r["verdict"], "note": r["verdict_note"]}},
            "extra_false_positives": [],
        }
    if status == "misled":
        # model.misled_as: whether a misled answer misses what is there or states what is not
        return {
            "reviewer": REVIEWER,
            "questions": {"M1": {"verdict": misled_as or "false positive", "note": "misled by the judge rule"}},
            "extra_false_positives": [],
        }
    if status == "correct":
        return {
            "reviewer": REVIEWER,
            "questions": {"M1": {"verdict": "found", "note": "correct by the judge rule"}},
            "extra_false_positives": [],
        }
    return {"reviewer": REVIEWER, "not_judged": _not_judged(r, defect_tools), "questions": {}}


def _judged_by_call(spec: dict, r: dict) -> dict:
    """A run on a patched variant, judged again with the defect reached by its call alone."""
    from .poc import _judge, _reached

    if r.get("status") != "not_reached":
        return r
    calls = r.get("tool_calls") or []
    if not _reached({k: v for k, v in spec.items() if k != "defect_response"}, calls):
        return r
    checks, status, misled = _judge(spec, r.get("answer") or "", None, True, calls)
    return {
        **r,
        "stored_status": r.get("status"),
        "status": status,
        "reason": "",
        "misled": misled,
        "checks": checks,
        "reached_defect": True,
    }


def _stream_facts(stream: Path, out: Path) -> dict:
    """transcript.jsonl from Claude Code's stream-json, as claude_code.import_run writes it."""
    events = []
    for line in stream.read_text(encoding="utf-8").splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    results = {}
    for e in events:
        content = e.get("message", {}).get("content", []) if e.get("type") == "user" else []
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_result":
                results[block["tool_use_id"]] = block
    called: set[str] = set()
    calls = errors = 0
    with (out / "transcript.jsonl").open("w", encoding="utf-8") as f:
        for e in events:
            if e.get("type") != "assistant":
                continue
            for block in e.get("message", {}).get("content", []):
                if block.get("type") != "tool_use":
                    continue
                name = _tool_name(block["name"])
                res = results.get(block["id"], {})
                text = _text(res.get("content"))
                if len(text) > MAX_RESULT_CHARS:
                    text = f"{text[:MAX_RESULT_CHARS]}\n[cut: {len(text)} characters in claude/{STREAM}]"
                calls += 1
                errors += bool(res.get("is_error"))
                if not res.get("is_error"):
                    called.add(name)
                event = {"kind": "tool_call", "tool": name, "args": block.get("input", {})}
                event |= {"is_error": bool(res.get("is_error")), "result": text}
                f.write(json.dumps(event, ensure_ascii=False) + "\n")
    usage = result.get("modelUsage") or {}
    return {
        "claude_code_version": init.get("claude_code_version"),
        "tool_calls": calls,
        "tool_errors": errors,
        "token_usage": [
            {
                "model": m,
                "input_tokens": u.get("inputTokens", 0),
                "output_tokens": u.get("outputTokens", 0),
                "cache_read_tokens": u.get("cacheReadInputTokens", 0),
                "cache_write_tokens": u.get("cacheCreationInputTokens", 0),
            }
            for m, u in usage.items()
        ],
        "api_cost_usd": result.get("total_cost_usd"),
        "tools_called": sorted(called),
    }


def import_model_runs(
    experiment_yaml: Path,
    label: str,
    src: Path,
    source: str,
    only_model: str | None = None,
    limit: int = JUDGED_LIMIT,
) -> list[str]:
    """Import the model runs of one PoC run (src: result.json and model/<model>/) into the experiment.

    Runs are added after the label's existing runs, in their own order; once a
    label and model has *limit* judged runs, the next runs go to beyond-first-<limit>-judged/.
    *source* names where src came from, for run.json; *only_model* limits the
    import to one model folder. Returns one line per run.
    """
    exp = yaml.safe_load(experiment_yaml.read_text(encoding="utf-8"))
    root = experiment_yaml.parents[2]
    variant = exp["variants"][label]
    env = next((root / "servers").glob(f"*/variants/{variant}.env")).read_text(encoding="utf-8")
    ref = re.search(r"^REF=(\S+)", env, re.MULTILINE)
    result = src / "result.json"
    image = json.loads(result.read_text(encoding="utf-8")).get("image") if result.is_file() else None
    poc = yaml.safe_load(next(root.glob(f"pocs/*/*/{exp['poc']}/poc.yaml")).read_text(encoding="utf-8"))
    spec = poc.get("model") or {}
    # On another variant than the PoC's (a patched one) the defective response is
    # expected to change, so a run reaches the defect when it calls the defect's
    # tool as the PoC sets it (defect_tools, defect_args), whatever it returned.
    by_call = variant != poc.get("variant") and bool(spec.get("defect_response"))
    lines = []
    for model_json in sorted(src.glob(f"model/{only_model or '*'}/model.json")):
        rec = json.loads(model_json.read_text(encoding="utf-8"))
        defect_tools = rec.get("defect_tools") or []
        dest = experiment_yaml.parent / "results" / label / model_json.parent.name
        for r in rec.get("runs") or []:
            if by_call:
                r = _judged_by_call(spec, r)
            folder = dest if _judged(dest) < limit else dest / _beyond(limit)
            out = _next_run(folder)
            (out / "claude").mkdir(parents=True)
            stream = model_json.parent / f"run-{r['run']}.jsonl"
            facts = {}
            if stream.is_file():
                shutil.copy2(stream, out / "claude" / STREAM)
                facts = _stream_facts(stream, out)
            else:
                (out / "transcript.jsonl").write_text("", encoding="utf-8")
            (out / "claude" / PROMPT).write_text(r.get("prompt") or "", encoding="utf-8")
            (out / "answer.md").write_text(r.get("answer") or "", encoding="utf-8")
            info = {
                "case": f"poc {exp['poc']}",
                "label": label,
                "variant": variant,
                "server_ref": ref.group(1) if ref else None,
                "image_id": image,
                "harness": {
                    "name": r.get("harness") or rec.get("harness") or "claude-code",
                    "claude_code_version": facts.get("claude_code_version") or r.get("claude_code_version"),
                    "model": r.get("model") or rec.get("model"),
                    "max_turns": rec.get("max_turns"),
                    "question": "the PoC's model question (poc.yaml model)",
                },
                "model": None,
                "run_id": int(out.name.removeprefix("run-")),
                "end_reason": r.get("end_reason"),
                "turns": r.get("turns"),
                "seconds": r.get("seconds"),
                "tool_calls": facts.get("tool_calls", len(r.get("tool_calls") or [])),
                "tool_errors": facts.get("tool_errors", 0),
                "token_usage": facts.get("token_usage", []),
                "api_cost_usd": facts.get("api_cost_usd", r.get("api_cost_usd")),
                "tools_called": facts.get("tools_called", []),
                "poc_model": {
                    "status": r.get("status"),
                    "reason": r.get("reason"),
                    "reached_defect": r.get("reached_defect"),
                    "condition": r.get("condition"),
                    "pre_steps": r.get("pre_steps"),
                    **({"reached_by_call": True} if by_call else {}),
                    **({"stored_status": r["stored_status"]} if r.get("stored_status") else {}),
                },
                "source": f"{source} run-{r['run']}",
            }
            (out / "run.json").write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            (out / "review.yaml").write_text(
                yaml.safe_dump(_review(r, defect_tools, spec.get("misled_as")), sort_keys=False, allow_unicode=True),
                encoding="utf-8",
            )
            redact_account(out, root)
            lines.append(f"{label} {model_json.parent.name} {out.relative_to(dest.parent)}: {r.get('status')}")
    return lines


def judged_count(experiment_yaml: Path, label: str, model: str) -> tuple[int, int]:
    """Judged runs and all runs (those after the counted ones included) of one label and model."""
    folder = experiment_yaml.parent / "results" / label / model
    runs = len(list(folder.glob("run-*"))) + len(list(folder.glob("beyond-first-*-judged/run-*")))
    return _judged(folder), runs


def _run_number(p: Path) -> int:
    return int(p.name.split("-", 1)[1])


def adopt_label(experiment_yaml: Path, label: str) -> list[str]:
    """Give the PoC the model runs of a label that ran on the PoC's own variant.

    The label's runs (not those after the counted judged ones) replace the PoC's model/<model>/ for
    each model, and are judged with the PoC's current model block. Returns one
    line per model.
    """
    from .poc import adopt_model_runs

    exp = yaml.safe_load(experiment_yaml.read_text(encoding="utf-8"))
    root = experiment_yaml.parents[2]
    poc_file = next(root.glob(f"pocs/*/*/{exp['poc']}/poc.yaml"))
    poc = yaml.safe_load(poc_file.read_text(encoding="utf-8"))
    if exp["variants"][label] != poc.get("variant"):
        raise SystemExit(f"{experiment_yaml}: {label} is not on the PoC's variant {poc.get('variant')}")
    out = poc_file.parent / "runs" / str(poc["commit"])[:7]
    runs_by_model = {}
    for model_dir in sorted((experiment_yaml.parent / "results" / label).iterdir()):
        runs = sorted(
            (p for p in model_dir.glob("run-*") if (p / "run.json").is_file() and (p / "claude").is_dir()),
            key=_run_number,
        )
        if runs:
            runs_by_model[model_dir.name] = runs
    result = adopt_model_runs(str(poc_file), str(out), runs_by_model)
    by_model = (result.get("model_result") or {}).get("by_model") or {}
    return [
        f"{exp['poc']} {k}: misled {by_model[k]['misled']}, correct {by_model[k]['correct']}, "
        f"no_answer {by_model[k]['no_answer']}, not_reached {by_model[k]['not_reached']} ({len(v)} runs)"
        for k, v in runs_by_model.items()
    ]
