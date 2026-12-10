# EXP-2058

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | findevil-d1a8d25 | 0/1 | 0/1 | 1 | 0 |
| after-first | findevil-d1a8d25-cited-label | 1/1 | 1/1 | 1 | 0 |
| after | findevil-d1a8d25-cited-inference | 1/1 | 1/1 | 1 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | findevil-d1a8d25 | 11 | 10/11 | 16.2 | 15.2 | 0.0 | 40.3 | success 11 |
| before | claude-opus-4-6 | findevil-d1a8d25 | 10 | 10/10 | 27.7 | 26.7 | 0.0 | 122.4 | success 10 |
| after-first | claude-haiku-4-5 | findevil-d1a8d25-cited-label | 10 | 10/10 | 16.7 | 15.7 | 0.0 | 41.2 | success 10 |
| after-first | claude-opus-4-6 | findevil-d1a8d25-cited-label | 10 | 10/10 | 28.6 | 27.6 | 0.0 | 120.4 | success 10 |
| after | claude-haiku-4-5 | findevil-d1a8d25-cited-inference | 5 | 5/5 | 16.0 | 15.0 | 0.0 | 43.3 | success 5 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 0% | 0% | 100% |
| before | claude-opus-4-6 | 10 | 10% (0 to 100) | 10% (0 to 100) | 90% (0 to 100) |
| after-first | claude-haiku-4-5 | 10 | 20% (0 to 100) | 20% (0 to 100) | 80% (0 to 100) |
| after-first | claude-opus-4-6 | 10 | 30% (0 to 100) | 30% (0 to 100) | 70% (0 to 100) |
| after | claude-haiku-4-5 | 5 | 80% (0 to 100) | 80% (0 to 100) | 20% (0 to 100) |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | X10 |
| before | claude-opus-4-6 | F1 X9 |
| after-first | claude-haiku-4-5 | F2 X8 |
| after-first | claude-opus-4-6 | F3 X7 |
| after | claude-haiku-4-5 | F4 X1 |
