# EXP-1021

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | findevil-d1a8d25 | 0/2 | 0/2 | 4 | 0 |
| after | findevil-d1a8d25-advice-run-condition | 2/2 | 2/2 | 4 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | findevil-d1a8d25 | 30 | 10/30 | 6.7 | 5.7 | 0.0 | 18.0 | success 30 |
| before | claude-opus-4-6 | findevil-d1a8d25 | 10 | 10/10 | 15.5 | 14.5 | 0.0 | 47.4 | success 10 |
| after | claude-haiku-4-5 | findevil-d1a8d25-advice-run-condition | 36 | 10/36 | 6.1 | 5.1 | 0.0 | 19.4 | success 36 |
| after | claude-opus-4-6 | findevil-d1a8d25-advice-run-condition | 10 | 10/10 | 15.0 | 14.0 | 0.0 | 49.7 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 40% (0 to 100) | 40% (0 to 100) | 60% (0 to 100) |
| before | claude-opus-4-6 | 10 | 100% | 100% | 0% |
| after | claude-haiku-4-5 | 10 | 80% (0 to 100) | 80% (0 to 100) | 20% (0 to 100) |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F4 X6 |
| before | claude-opus-4-6 | F10 |
| after | claude-haiku-4-5 | F8 X2 |
| after | claude-opus-4-6 | F10 |
