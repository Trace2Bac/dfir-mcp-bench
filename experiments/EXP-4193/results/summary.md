# EXP-4193

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | mcp-velociraptor-1f97a4f | 0/2 | 0/2 | 4 | 0 |
| after | mcp-velociraptor-1f97a4f-realtime-timeout | 2/2 | 2/2 | 4 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | mcp-velociraptor-1f97a4f | 5 | 5/5 | - | 2.0 | 0.0 | 601.0 | no result 5 |
| after | claude-haiku-4-5 | mcp-velociraptor-1f97a4f-realtime-timeout | 5 | 5/5 | 10.4 | 9.4 | 0.0 | 274.1 | success 5 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 5 | 0% | 0% | 100% |
| after | claude-haiku-4-5 | 5 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | X5 |
| after | claude-haiku-4-5 | F5 |
