# EXP-4127

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | trudi-88fbca7 | 0/2 | 0/3 | 2 | 0 |
| after-first | trudi-88fbca7-strings-cut-field | 2/2 | 3/3 | 2 | 0 |
| after | trudi-88fbca7-cut-note | 2/2 | 3/3 | 2 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | trudi-88fbca7 | 8 | 3/8 | 4.0 | 3.0 | 0.0 | 26.3 | success 8 |
| after-first | claude-haiku-4-5 | trudi-88fbca7-strings-cut-field | 8 | 5/8 | 5.4 | 4.4 | 0.2 | 25.2 | success 8 |
| after | claude-haiku-4-5 | trudi-88fbca7-cut-note | 10 | 3/10 | 4.9 | 3.9 | 0.0 | 27.5 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 3 | 33% (0 to 100) | 33% (0 to 100) | 67% (0 to 100) |
| after-first | claude-haiku-4-5 | 5 | 60% (0 to 100) | 60% (0 to 100) | 40% (0 to 100) |
| after | claude-haiku-4-5 | 3 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F1 X2 |
| after-first | claude-haiku-4-5 | F3 X2 |
| after | claude-haiku-4-5 | F3 |
