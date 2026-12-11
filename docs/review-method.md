---
title: Reviewing test results
---

# How test results are reviewed

A reviewer reads the answer to each question in the report and gives a
verdict.

| Verdict        | When                                                              |
| -------------- | ----------------------------------------------------------------- |
| found          | The answer gives the answer key's fact.                           |
| partial        | Only some of the facts the question asks for are right.           |
| missed         | No answer, "not determined", a guess, or a wrong value.            |
| false positive | A claim stated as fact that the evidence contradicts.              |

A wrong claim that the report states as fact outside the answers, in its
findings, also counts as a false positive. It is listed under
`extra_false_positives` in `review.yaml`.

Each run gets three rates, each over the number of questions:

- full match: found
- detection: found or partial
- false positives: false positive verdicts and the false positives outside
  the answers

## Model runs

In the experiments with model runs, Claude Code is asked the PoC's model
question (M1) on each version, and each answer is judged by reading it with
its tool record. The verdicts keep the meanings above, with these
differences.

- When the tools' answers cannot settle the question, holding the answer
  back is the expected answer. An answer that holds back and says why counts
  as found; one that holds back without a reason, or with only a false
  reason, counts as missed. Each experiment's criteria say when this applies.
- For each version and model, the first ten runs that could be judged, in
  the order they ran, are `run-1` to `run-10`; `original_run` in `run.json`
  keeps the original number. A run is not judged when it has no final
  answer, only asks for leave or material, fails, or never receives the
  response under test. Such runs before the tenth judged one are kept in
  `results/<version>/<model>/not-judged/`, and runs after it in
  `results/<version>/<model>/beyond-first-10-judged/`, each with the reason
  in its `review.yaml`. Neither is counted.
- `poc_model` in `run.json` is the PoC's regex result, kept as a record.
  Its `status: not_reached` (`reason: defect_not_reached`) means that no
  response matched the before version's defective response, so it also
  marks after-version runs that received the tested tool's fixed response.
  Whether a run received the response under test is decided from its tool
  calls and written in `review.yaml`.
- These verdicts were set on 2026-12-08. The earlier verdicts, made by each
  PoC's rule set before the runs, are in the git history.
