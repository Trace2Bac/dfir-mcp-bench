# EXP-2056

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | sift-kernel-ea51bec | 0/3 | 0/7 | 9 | 3 |
| after | sift-kernel-ea51bec-category-args | 3/3 | 7/7 | 9 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | sift-kernel-ea51bec | 5 | 5/5 | 22.4 | 21.4 | 7.0 | 60.6 | success 5 |
| after | claude-haiku-4-5 | sift-kernel-ea51bec-category-args | 5 | 5/5 | 8.4 | 7.4 | 3.4 | 16.0 | success 5 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 5 | 20% (0 to 100) | 20% (0 to 100) | 80% (0 to 100) |
| after | claude-haiku-4-5 | 5 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F1 X4 |
| after | claude-haiku-4-5 | F5 |
