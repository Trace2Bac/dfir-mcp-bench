"""python -m bench <command>: run, summary, review, check, ... (see bench.sh)."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path

import yaml

from . import claude_code, poc_experiment
from .case import load_case
from .check import check_experiment
from .investigate import answer_section, import_from_experiment, investigate_args, write_briefing
from .model import Model, ModelConfig
from .poc import model_key, poc_models, rejudge_poc, run_poc, summarize_pocs
from .review import review_case
from .run import RunOptions, run_case
from .scan_claims import check_experiment as scan_claims
from .scan_claims import report as scan_claims_report
from .summary import summarize


def _env(name: str, default: str) -> str:
    return os.environ.get(name) or default


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bench")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run one case on one server variant")
    run.add_argument("case", type=Path, help="path to cases/<id>/case.yaml")
    run.add_argument("--variant", required=True, help="server variant name, recorded in the results")
    run.add_argument("--label", help="label of the variant in the experiment, e.g. before (default: the variant)")
    run.add_argument("--run-id", type=int, default=1, help="repeat number, names the run-<n> folder")
    run.add_argument("--scripted", action="store_true", help="make the case's scripted calls instead of using a model")
    run.add_argument("--evidence-root", type=Path, default=Path(_env("BENCH_EVIDENCE", "/evidence")))
    run.add_argument(
        "--results-root",
        type=Path,
        default=Path(_env("BENCH_RESULTS", "/results")),
        help="the experiment's results folder",
    )
    run.add_argument(
        "--server-cmd",
        default=_env("BENCH_SERVER_CMD", "mulder serve --db-dir ${DB_DIR}"),
        help="command that starts the MCP server on stdio; ${DB_DIR} is a fresh folder per run, "
        "${EVIDENCE} the case's evidence folder",
    )
    run.add_argument("--model-base-url", default=_env("MODEL_BASE_URL", "http://host.docker.internal:1234/v1"))
    run.add_argument("--model", default=_env("MODEL_NAME", ""))
    run.add_argument("--api-key", default=_env("MODEL_API_KEY", "lm-studio"))
    run.add_argument("--temperature", type=float, default=float(_env("TEMPERATURE", "0")))
    run.add_argument("--timeout", type=float, default=float(_env("MODEL_TIMEOUT_S", "900")))
    run.add_argument("--max-tokens", type=int, default=int(_env("MODEL_MAX_TOKENS", "0")))
    run.add_argument("--reasoning-effort", default=_env("MODEL_REASONING_EFFORT", ""))

    poc = sub.add_parser("poc", help="run one PoC: scripted MCP calls, then its model block if it has one")
    poc.add_argument("poc", type=Path, help="path to pocs/<problem>/<server>/<case-id>/poc.yaml")
    poc.add_argument("--out", type=Path, required=True, help="folder for transcript.json and result.json")
    poc.add_argument("--no-model", action="store_true", help="skip the model block (keeps the last model result)")
    poc.add_argument("--models", help="comma-separated models for the model block instead of model.models")
    rejudge = sub.add_parser("poc-rejudge", help="judge a PoC's kept model answers again with its current model block")
    rejudge.add_argument("poc", type=Path, help="path to pocs/<problem>/<server>/<case-id>/poc.yaml")
    rejudge.add_argument("--out", type=Path, required=True, help="the run folder holding result.json and model/")
    poc_models_ = sub.add_parser(
        "poc-models", help="print the model block's models, one per line (local ones as local)"
    )
    poc_models_.add_argument("poc", type=Path)
    poc_models_.add_argument("--models", help="comma-separated override, as for poc")
    poc_summary = sub.add_parser("poc-summary", help="reproduced / not reproduced per server and problem")
    poc_summary.add_argument("root", type=Path, help="path to pocs/")

    summary = sub.add_parser("summary", help="write summary.md: labels and models over all runs")
    summary.add_argument("results", type=Path, help="path to experiments/<id>/results")
    summary.add_argument("--labels", nargs="*", help="label order for the table, e.g. before after")

    review = sub.add_parser("review", help="review model runs question by question")
    review.add_argument("case", type=Path, help="path to cases/<id>/case.yaml")
    review.add_argument("results", type=Path, help="path to experiments/<id>/results")
    review.add_argument("--reviewer", default=_env("REVIEWER", ""), help="name recorded in review.yaml")
    review.add_argument("--model", help="only runs of this model folder")

    pes = sub.add_parser("poc-exp-summary", help="harness: poc - write summary.md from each label's latest PoC run")
    pes.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    pes.add_argument("results", type=Path, help="folder holding that experiment's runs")

    pei = sub.add_parser(
        "poc-exp-import", help="harness: poc - import a PoC run's model runs into a label as Claude Code runs"
    )
    pei.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    pei.add_argument("label", help="the label the PoC run was made on")
    pei.add_argument("src", type=Path, help="the PoC run folder (result.json and model/<model>/)")
    pei.add_argument("--source", required=True, help="where src came from, for run.json")
    pei.add_argument("--model", help="only this model folder of src")
    pei.add_argument("--judged", type=int, default=10, help="judged runs counted per label and model")

    pea = sub.add_parser(
        "poc-exp-adopt", help="harness: poc - give the PoC the model runs of a label on the PoC's own variant"
    )
    pea.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    pea.add_argument("label")

    pej = sub.add_parser(
        "poc-exp-judged", help="harness: poc - print the judged and all model runs of a label and model"
    )
    pej.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    pej.add_argument("label")
    pej.add_argument("model", help="the model folder, e.g. claude-haiku-4-5")

    pec = sub.add_parser(
        "poc-exp-check", help="harness: poc - compare each label's PoC run with the experiment's scripted_expect"
    )
    pec.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    pec.add_argument("results", type=Path, help="folder holding that experiment's runs")

    check = sub.add_parser("check", help="compare scripted results with the experiment's scripted_expect")
    check.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    check.add_argument("results", type=Path, help="folder holding that experiment's scripted runs")
    imp = sub.add_parser("import-investigate", help="import a mulder investigate run into an experiment")
    imp.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    imp.add_argument("label", help="label of the variant the run used")
    imp.add_argument("mulder_cases", type=Path, help="mulder's cases folder (--db-dir) of that run")
    imp.add_argument("case_id", help="the CASE_ID given to mulder investigate")
    imp.add_argument("--image-id", help="ID of the image the run used")
    imp.add_argument("--run", type=int, help="run-<n> to write (default: the next free number)")
    brief = sub.add_parser("briefing", help="write MULDER.md (case briefing and questions) into an evidence folder")
    brief.add_argument("case", type=Path, help="path to cases/<id>/case.yaml")
    brief.add_argument("evidence_dir", type=Path, help="the evidence folder mulder will read")
    brief.add_argument("container_path", help="that folder's path inside the container")
    brief.add_argument("--experiment", type=Path, help="experiment.yaml; its harness_options.answer_section applies")
    args_ = sub.add_parser("investigate-args", help="print mulder investigate flags from an experiment")
    args_.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    cprep = sub.add_parser("claude-prepare", help="write the claude-code prompt and MCP config into a work folder")
    cprep.add_argument("case", type=Path, help="path to cases/<id>/case.yaml")
    cprep.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    cprep.add_argument("work", type=Path, help="the run's working folder")
    cprep.add_argument("container_path", help="the evidence folder's path inside the container")
    cprep.add_argument("case_id", help="case ID for scan_evidence")
    cargs = sub.add_parser("claude-args", help="print claude flags from an experiment")
    cargs.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    cargs.add_argument("--model", help="use this model instead of harness_options.model")
    ctools = sub.add_parser("claude-tools", help="print the mulder tools an experiment allows, if it limits them")
    ctools.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    sub.add_parser("claude-progress", help="print a progress line per stream-json event on stdin")
    sc = sub.add_parser("scan-claims", help="compare the images each run scanned with those its answer claims")
    sc.add_argument("experiment", type=Path, help="path to experiments/<id>")
    sc.add_argument(
        "--tool", required=True, help="the scanning tool, e.g. yara_scan_files; several separated by commas"
    )
    sc.add_argument("--images", nargs="+", required=True, help="the evidence images by file name")
    cimp = sub.add_parser("import-claude", help="import a claude-code run into an experiment")
    cimp.add_argument("experiment", type=Path, help="path to experiments/<id>/experiment.yaml")
    cimp.add_argument("label", help="label of the variant the run used")
    cimp.add_argument("work", type=Path, help="the run's working folder")
    cimp.add_argument("case_id", help="the case ID given to scan_evidence")
    cimp.add_argument("--image-id", help="ID of the image the run used")
    cimp.add_argument("--run", type=int, help="run-<n> to write (default: the next free number)")
    cimp.add_argument("--model", help="the model the run used, when not harness_options.model")
    return parser


def _run(args: argparse.Namespace) -> None:
    case = load_case(args.case)
    model = None
    if not args.scripted:
        model = Model(
            ModelConfig(
                args.model_base_url,
                args.model,
                args.api_key,
                args.temperature,
                args.timeout,
                args.max_tokens,
                args.reasoning_effort,
            )
        )
    opts = RunOptions(
        args.variant,
        args.label or args.variant,
        args.evidence_root,
        args.results_root,
        args.server_cmd,
        model,
        args.run_id,
    )
    out = asyncio.run(run_case(case, opts))
    if not (out / "score.json").exists():  # a model run: judged with ./bench.sh review
        print(f"{case.id} {opts.label} [{args.variant}] -> {out}")
        return
    score = json.loads((out / "score.json").read_text())
    print(
        f"{case.id} {opts.label} [{args.variant}] scripted: {score['passed']}/{score['total']} questions, "
        f"{score['facts_found']}/{score['facts_total']} facts -> {out}"
    )
    for q in score["questions"]:
        print(f"  {q['id']}: {'PASS' if q['passed'] else 'FAIL'}" + ("" if q["passed"] else f"  {q}"))


def _check(args: argparse.Namespace) -> None:
    name = args.experiment.parent.name
    problems = check_experiment(args.experiment, args.results)
    for line in problems:
        print(f"FAIL {name} {line}")
    if problems:
        raise SystemExit(1)
    print(f"ok   {name}")


def main() -> None:
    args = _parser().parse_args()
    if args.command == "run":
        _run(args)
    elif args.command == "poc":
        models = [m for m in (args.models or "").split(",") if m.strip()] or None
        r = run_poc(str(args.poc), str(args.out), with_model=not args.no_model, models=models)
        print(f"{r['case_id']} {r['server']} {r['result']}")
        for key, m in (r.get("model_result") or {}).get("by_model", {}).items():
            line = f"  {key}: misled {m['misled']}/{m['runs']}"
            line += f", tool_failed {m['tool_failed']}" if m["tool_failed"] else ""
            line += f", failed {m['failed']}" if m["failed"] else ""
            print(line + (f" ({m['error']})" if m.get("error") else ""))
    elif args.command == "poc-rejudge":
        r = rejudge_poc(str(args.poc), str(args.out))
        for key, m in (r.get("model_result") or {}).get("by_model", {}).items():
            print(
                f"{r['case_id']} {key}: misled {m['misled']}, correct {m['correct']}, no_answer {m['no_answer']}, not_reached {m['not_reached']}, tool_failed {m['tool_failed']}"
            )
    elif args.command == "poc-models":
        poc = yaml.safe_load(args.poc.read_text())
        override = [m for m in (args.models or "").split(",") if m.strip()] or None
        for name in poc_models(poc, override):
            print("local" if model_key(name) != name else name)
    elif args.command == "poc-summary":
        print(summarize_pocs(str(args.root)), end="")
    elif args.command == "summary":
        text = summarize(args.results, args.labels)
        (args.results / "summary.md").write_text(text)
        print(text, end="")
    elif args.command == "review":
        review_case(args.case, args.results, args.reviewer, args.model)
    elif args.command == "poc-exp-summary":
        print(poc_experiment.write_summary(args.experiment, args.results))
    elif args.command == "poc-exp-import":
        for line in poc_experiment.import_model_runs(
            args.experiment, args.label, args.src, args.source, args.model, args.judged
        ):
            print(line)
    elif args.command == "poc-exp-adopt":
        for line in poc_experiment.adopt_label(args.experiment, args.label):
            print(line)
    elif args.command == "poc-exp-judged":
        print(*poc_experiment.judged_count(args.experiment, args.label, args.model))
    elif args.command == "poc-exp-check":
        problems = poc_experiment.check(args.experiment, args.results)
        for line in problems:
            print(f"{args.experiment}: {line}")
        if problems:
            raise SystemExit(1)
        print(f"{args.experiment}: ok")
    elif args.command == "check":
        _check(args)
    elif args.command == "investigate-args":
        print(investigate_args(args.experiment))
    elif args.command == "briefing":
        section = answer_section(args.experiment) if args.experiment else False
        print(write_briefing(args.case, args.evidence_dir, args.container_path, section))
    elif args.command == "claude-prepare":
        claude_code.prepare(args.case, args.experiment, args.work, args.container_path, args.case_id)
    elif args.command == "claude-args":
        print(claude_code.claude_args(args.experiment, args.model))
    elif args.command == "claude-tools":
        print(claude_code.tools(args.experiment))
    elif args.command == "claude-progress":
        claude_code.progress()
    elif args.command == "scan-claims":
        print(scan_claims_report(scan_claims(args.experiment / "results", args.tool, args.images)))
    elif args.command == "import-claude":
        out = claude_code.import_run(
            args.experiment, args.label, args.work, args.case_id, args.image_id, args.run, args.model
        )
        print(f"{args.label}: imported -> {out}; judge it with ./bench.sh review")
    elif args.command == "import-investigate":
        out = import_from_experiment(
            args.experiment, args.label, args.mulder_cases, args.case_id, args.image_id, args.run
        )
        print(f"{args.label}: imported -> {out}; judge it with ./bench.sh review")


if __name__ == "__main__":
    main()
