# EXP-1061

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | mcp-dfir-305fcad | 0/1 | 0/2 | 9 | 0 |
| after | mcp-dfir-305fcad-recover-size-check | 1/1 | 2/2 | 9 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | mcp-dfir-305fcad | 19 | 10/19 | 29.3 | 29.0 | 2.7 | 52.2 | error 8, success 11 |
| before | claude-opus-4-6 | mcp-dfir-305fcad | 25 | 10/25 | 30.4 | 31.0 | 2.0 | 93.9 | error 15, success 10 |
| after | claude-haiku-4-5 | mcp-dfir-305fcad-recover-size-check | 10 | 0/10 | 31.0 | 31.7 | 1.7 | 59.6 | error 10 |
| after | claude-opus-4-6 | mcp-dfir-305fcad-recover-size-check | 35 | 12/35 | 31.1 | 31.7 | 3.1 | 109.0 | error 23, success 12 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 0% | 0% | 100% |
| before | claude-opus-4-6 | 10 | 0% | 0% | 100% |
| after | claude-opus-4-6 | 12 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | X10 |
| before | claude-opus-4-6 | X10 |
| after | claude-opus-4-6 | F12 |
