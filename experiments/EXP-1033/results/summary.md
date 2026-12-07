# EXP-1033

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | trudi-88fbca7 | 0/3 | 0/6 | 20 | 2 |
| after | trudi-88fbca7-reset-clears | 3/3 | 6/6 | 20 | 1 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | trudi-88fbca7 | 10 | 10/10 | 6.4 | 5.4 | 0.5 | 27.3 | success 10 |
| after | claude-haiku-4-5 | trudi-88fbca7-reset-clears | 10 | 10/10 | 6.1 | 5.1 | 0.9 | 21.0 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 20% (0 to 100) | 20% (0 to 100) | 80% (0 to 100) |
| after | claude-haiku-4-5 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F2 X8 |
| after | claude-haiku-4-5 | F10 |
