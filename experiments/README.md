# Experiments

One folder per verification of a server change:

```
experiments/EXP-<nnn>/
  experiment.yaml   what changed, links, case, harness, variant per label,
                    expected scripted scores, status and conclusion
  results/
    summary.md      one row per label and model over all runs
    <label>/<model>/run-<n>/
```

`<model>` is the model's name (the planner's for `mulder investigate`), or
`scripted` for runs without a model; settings such as reasoning or effort
are in each `run.json`. A new run takes the next free `run-<n>`; `review.yaml`
next to it holds the reviewer's verdicts.

## experiment.yaml

| Field | Meaning |
|---|---|
| (folder) | `EXP-<nnn>`, the identifier to cite. New experiments take the next number. When the list is cleaned up, experiments may be removed and the rest renumbered, so cite a commit or tag (see below), not a branch |
| `title`, `server` | a title, which may change, and the MCP server it is about (a folder in `servers/`: `mulder` or `findevil`) |
| `status` | `planned`, `in-progress` or `done` |
| `change` | what differs between the labels, or what the baseline is for |
| `links` | issues, pull requests, dataset pages |
| `case` | the test in `cases/`; the case names its dataset |
| `harness` | what ran it: `bench-runner` (`runner/` with a local model or scripted calls), `mulder-investigate` (mulder's orchestrator) or `claude-code` (Claude Code with the experiment's server) |
| `harness_options` | for `mulder-investigate`: `models` per role, `effort`, how it authenticated, and `answer_section` (ask the report for a "Case Questions" section with `Case Q<n>:` lines, which `review` shows per question); for `claude-code`: `model`, `effort`, `answer_section`, `instruction`, one line added to the end of the prompt for every label, and `tools`, the only server tools the agent may use (the others are removed from its tool list) |
| `variants` | label to server variant (`servers/<server>/variants/<name>.env`) |
| `scripted_expect` | scripted scores per label; the check fails when a scripted run reaches a different score |
| `answered_from` | optional: what the scripted questions are answered from, `tool output` (the default) or `call record`; the site names the questions and facts scores after it ("Questions answered by the tools" or "Questions answered from the call record") |
| `criteria` | how the answers are judged, written before the runs, so that the rules cannot be fitted to the results |
| `label_groups` | optional: groups of labels for the site's tables, each with a `name` and `labels` (label: short name), plus `name_ko` and `labels_ko` |
| `conclusion` | what the results show, and their limits |
| `title_ko`, `change_ko`, `criteria_ko`, `conclusion_ko` | optional Korean text for the site's Korean pages; the plain fields are English and the default |

### harness: poc

An experiment can run a matrix PoC (`pocs/<problem>/<server>/<case-id>/poc.yaml`)
in place of a case: the same PoC on each label's variant, with no model, to
test a change against the defect the PoC shows. It is written like a scripted
experiment (EXP-001), with these fields in place of `case`. Numbering:
`EXP-1nnn` for a chapter 1 problem, `EXP-3nnn` for a chapter 3 problem.

| Field | Meaning |
|---|---|
| `harness` | `poc` |
| `poc` | the PoC's case ID, for example `P3075-065` |
| `questions` | what the test answers, as a case's questions: `id`, `text` (and `text_ko`) and `checks`, the PoC checks (its `expect` entries, counted from 1) that show the defect. A question passes when all of them fail, that is when the defect's scene is gone; those checks are its facts |
| `normal_checks` | PoC checks of what the tools should still do; `./bench.sh check` fails when one of them fails on any label. They are not scored or shown |
| `variants`, `scripted_expect` | as for a scripted case: label to variant, and the questions and facts each label must reach |
| `keep_files` | optional: paths, separated by spaces as for a PoC's `data`, of files to keep after each run, with `${DB_DIR}` and the like as in the PoC, for example `${DB_DIR}/audit.json` for a server's call record, and the values the PoC's steps saved such as `${JOB}`. Each run keeps them under `files/` in its run folder (by file name, or with as many parent folders as tell apart two kept files of the same name), and the site shows them side by side by version |

`./bench.sh run EXP-nnnn` keeps each run under `results/<label>/poc/run-<n>/`
(result.json, transcript.json and the kept files, as for any PoC run) and writes
`results/summary.md` in the scripted form. `./bench.sh check` reruns the PoC
on each variant. The site shows the experiment as a scripted one: its
questions, the facts behind them, the kept files and the PoC's steps as the
tool calls, side by side by version. The PoC runner is copied into the server
image, so build the variants again (`./bench.sh build <variant>`) after
changing `runner/`.

#### Model runs

A PoC's `model` block (a question for a model and the rule its answers are
judged by) can also be asked through Claude Code on each label's variant.
Those runs are kept as Claude Code runs are, under
`results/<label>/<model>/run-<n>/` (`run.json`, `transcript.jsonl` with the
tool calls, `answer.md`, `claude/` with the prompt and `stream.jsonl`, and
`review.yaml`), and the model's own record (`model.json`, the judge and
reading files, the batches) sits next to them in `results/<label>/<model>/`.
The site shows them in the same experiment, after the scripted runs.

| Field | Meaning |
|---|---|
| `model_questions` | the question asked: `id` (`M1`), `text` and `text_ko`, as in the PoC's `model` block. The site lists it with the PoC questions and judges it on the model runs only |
| `criteria` | the PoC's judging rule in words: what counts as correct (found), as misled (false positive), and which runs are not judged |

`./bench.sh poc-exp-models EXP-nnnn [label...] [--models a,b] [--judged N] [--max-runs N]`
asks the model block on each label's variant in batches, one PoC run each
(as many model runs as are still needed), until each label and model has N judged runs
(default 5, at most `--max-runs` runs, default 8; Haiku unless `--models`). A label on the PoC's own variant first takes the model runs kept
with the PoC. Each run is imported with its `review.yaml` from the PoC's judge
rule. On a label whose variant is not the PoC's own (a patched one), the
PoC's `defect_response` is not asked for, since the patch is meant to change
that response: a run reaches the defect when it calls the defect's tool with
the PoC's `defect_args` (run.json `poc_model.reached_by_call`). Runs after the
Nth judged one go to
`results/<label>/<model>/beyond-first-<N>-judged/`, and summary.md gets the
model rows. A label on the PoC's own variant (usually `before`) then gives
its runs back to the PoC as the PoC's model runs (`python -m bench
poc-exp-adopt <experiment.yaml> <label>`, also run by itself afterwards),
judged with the PoC's current model block. Read every answer afterwards and
change a verdict where the reading differs, noting why.

`review.yaml` gives the verdict on `M1`: `found` for a correct answer, `false
positive` for a misled one. A run that gave no conclusion, or did not call the
tool the defect is in, has no verdict: its `review.yaml` gives the reason in
`not_judged`, with `questions: {}`, and the site shows it as not judged.
`run.json` names in `source` the record the run was taken from. The model rows
of `results/summary.md` come from `runner/bench/summary.py`, under the scripted
rows.

In `change`, `criteria` and `conclusion`, a blank line starts a new paragraph
and lines that start with `- ` form a list, so write them as literal blocks
(`|`).

## Files of a run

| File | Contents |
|---|---|
| `run.json` | case, label, variant, run number, end reason (`success` for Claude Code; `final_answer`, `max_turns`, `max_tokens`, `model_error` for bench-runner), server commit (`server_ref`), image ID (`image_id`), model URL, name and settings, harness settings, turns, seconds, tool calls and errors, tools called; for scripted runs also the questions and facts reached |
| `transcript.jsonl` | every prompt, model reply, tool call and tool result, with timings |
| `answer.md` | the model's final answer (or the scripted tool output) |
| `score.json` | scripted runs only: per question, whether the tool output holds every expected fact |
| `review.yaml` | model runs: the reviewer's verdict per question (found, partial, missed, false positive) and contradicted claims outside the questions |
| `server-db/` | bench-runner runs: mulder's audit log (every tool call with an output hash), its log and console output; the case database is not published |
| `claude/`, `mulder/`, `findevil/` | Claude Code runs: the prompt, the MCP configuration and the raw event stream (`stream.jsonl`), and the server's audit log and log. The signed-in account's email and names are replaced with [examiner] |

Results are committed so that a claim can cite them. Link to a file at a
commit or tag, for example
`https://github.com/Trace2Bac/dfir-mcp-bench/blob/<tag>/experiments/EXP-001/results/summary.md`,
not to a branch, since a later run replaces the folder.
