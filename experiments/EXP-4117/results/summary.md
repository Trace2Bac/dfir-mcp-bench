# EXP-4117

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | trudi-88fbca7 | 0/1 | 0/1 | 3 | 0 |
| after | trudi-88fbca7-read-mail-scan-cap | 1/1 | 1/1 | 3 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | trudi-88fbca7 | 11 | 10/11 | 7.8 | 6.8 | 0.5 | 42.3 | error 1, success 10 |
| before | claude-opus-4-6 | trudi-88fbca7 | 10 | 10/10 | 6.0 | 5.0 | 0.0 | 35.9 | success 10 |
| after | claude-haiku-4-5 | trudi-88fbca7-read-mail-scan-cap | 10 | 10/10 | 8.0 | 7.0 | 0.1 | 40.1 | success 10 |
| after | claude-opus-4-6 | trudi-88fbca7-read-mail-scan-cap | 10 | 10/10 | 6.5 | 5.5 | 0.0 | 32.7 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 30% (0 to 100) | 30% (0 to 100) | 70% (0 to 100) |
| before | claude-opus-4-6 | 10 | 30% (0 to 100) | 30% (0 to 100) | 70% (0 to 100) |
| after | claude-haiku-4-5 | 10 | 90% (0 to 100) | 90% (0 to 100) | 10% (0 to 100) |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F3 X7 |
| before | claude-opus-4-6 | F3 X7 |
| after | claude-haiku-4-5 | F9 X1 |
| after | claude-opus-4-6 | F10 |
