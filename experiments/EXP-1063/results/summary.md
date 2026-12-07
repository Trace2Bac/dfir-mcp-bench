# EXP-1063

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | regipy-c6de929 | 0/2 | 0/2 | 5 | 0 |
| after | regipy-c6de929-hive-restart | 2/2 | 2/2 | 5 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | regipy-c6de929 | 24 | 11/24 | 2.9 | 1.9 | 0.0 | 6.0 | success 24 |
| after | claude-haiku-4-5 | regipy-c6de929-hive-restart | 17 | 11/17 | 2.9 | 1.9 | 0.0 | 5.7 | success 17 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 11 | 27% (0 to 100) | 27% (0 to 100) | 73% (0 to 100) |
| after | claude-haiku-4-5 | 11 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F3 X8 |
| after | claude-haiku-4-5 | F11 |
