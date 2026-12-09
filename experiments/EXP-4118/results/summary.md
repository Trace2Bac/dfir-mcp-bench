# EXP-4118

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | findevil-d1a8d25 | 0/2 | 0/5 | 3 | 0 |
| after | findevil-d1a8d25-verdict-caveats | 2/2 | 5/5 | 3 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | findevil-d1a8d25 | 10 | 10/10 | 8.0 | 7.0 | 0.0 | 19.9 | success 10 |
| before | claude-opus-4-6 | findevil-d1a8d25 | 9 | 9/9 | 11.0 | 10.0 | 0.0 | 82.4 | success 9 |
| after | claude-haiku-4-5 | findevil-d1a8d25-verdict-caveats | 5 | 5/5 | 8.6 | 7.6 | 0.0 | 25.9 | success 5 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 10% (0 to 100) | 10% (0 to 100) | 90% (0 to 100) |
| before | claude-opus-4-6 | 9 | 89% (0 to 100) | 89% (0 to 100) | 11% (0 to 100) |
| after | claude-haiku-4-5 | 5 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F1 X9 |
| before | claude-opus-4-6 | F8 X1 |
| after | claude-haiku-4-5 | F5 |
