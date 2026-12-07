# EXP-3068

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | savvydfir-mcp-9ac8e47 | 0/1 | 0/2 | 3 | 0 |
| after | savvydfir-mcp-9ac8e47-own-dump | 1/1 | 2/2 | 3 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | savvydfir-mcp-9ac8e47 | 10 | 10/10 | 5.5 | 4.5 | 0.0 | 14.9 | success 10 |
| after | claude-haiku-4-5 | savvydfir-mcp-9ac8e47-own-dump | 10 | 10/10 | 4.5 | 3.5 | 0.0 | 12.3 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 30% (0 to 100) | 30% (0 to 100) | 70% (0 to 100) |
| after | claude-haiku-4-5 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F3 X7 |
| after | claude-haiku-4-5 | F10 |
