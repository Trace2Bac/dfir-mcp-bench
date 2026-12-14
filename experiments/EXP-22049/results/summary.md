# EXP-22049

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | savvydfir-mcp-9ac8e47 | 0/1 | 0/1 | 5 | 0 |
| after | savvydfir-mcp-9ac8e47-sigma-detectors | 1/1 | 1/1 | 5 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | savvydfir-mcp-9ac8e47 | 5 | 5/5 | 7.2 | 6.2 | 1.2 | 30.7 | success 5 |
| after | claude-haiku-4-5 | savvydfir-mcp-9ac8e47-sigma-detectors | 5 | 5/5 | 9.8 | 8.8 | 2.8 | 37.3 | success 5 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 5 | 20% (0 to 100) | 40% (0 to 100) | 0% |
| after | claude-haiku-4-5 | 5 | 60% (0 to 100) | 80% (0 to 100) | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F1 P1 M3 |
| after | claude-haiku-4-5 | F3 P1 M1 |
