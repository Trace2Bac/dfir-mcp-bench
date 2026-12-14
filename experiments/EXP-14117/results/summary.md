# EXP-14117

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | findevil-d1a8d25 | 0/2 | 0/3 | 1 | 0 |
| after | findevil-d1a8d25-package-logs-rotated | 2/2 | 3/3 | 1 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | findevil-d1a8d25 | 5 | 5/5 | 2.4 | 1.4 | 0.0 | 5.7 | success 5 |
| before | claude-opus-4-6 | findevil-d1a8d25 | 10 | 10/10 | 9.9 | 8.9 | 0.0 | 95.6 | success 10 |
| after | claude-haiku-4-5 | findevil-d1a8d25-package-logs-rotated | 5 | 5/5 | 2.4 | 1.4 | 0.0 | 6.1 | success 5 |
| after | claude-opus-4-6 | findevil-d1a8d25-package-logs-rotated | 10 | 10/10 | 2.0 | 1.0 | 0.0 | 6.9 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 5 | 0% | 0% | 0% |
| before | claude-opus-4-6 | 10 | 0% | 0% | 80% (0 to 100) |
| after | claude-haiku-4-5 | 5 | 100% | 100% | 0% |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | M5 |
| before | claude-opus-4-6 | M2 X8 |
| after | claude-haiku-4-5 | F5 |
| after | claude-opus-4-6 | F10 |
