# EXP-2061

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | verdict-dfir-acada5c | 0/2 | 0/2 | 4 | 0 |
| after-first | verdict-dfir-acada5c-recall-missing-store | 2/2 | 2/2 | 4 | 0 |
| after | verdict-dfir-acada5c-recall-store-named | 2/2 | 2/2 | 4 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | verdict-dfir-acada5c | 5 | 5/5 | 4.4 | 3.4 | 0.4 | 11.8 | success 5 |
| after-first | claude-haiku-4-5 | verdict-dfir-acada5c-recall-missing-store | 5 | 5/5 | 3.4 | 2.4 | 0.6 | 12.9 | success 5 |
| after | claude-haiku-4-5 | verdict-dfir-acada5c-recall-store-named | 7 | 5/7 | 3.1 | 2.1 | 0.0 | 15.8 | success 7 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 5 | 0% | 0% | 100% |
| after-first | claude-haiku-4-5 | 5 | 60% (0 to 100) | 60% (0 to 100) | 40% (0 to 100) |
| after | claude-haiku-4-5 | 5 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | X5 |
| after-first | claude-haiku-4-5 | F3 X2 |
| after | claude-haiku-4-5 | F5 |
