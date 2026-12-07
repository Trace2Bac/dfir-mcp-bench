# EXP-1040

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | sift-mcp-5ef6081 | 0/1 | 0/1 | 3 | 0 |
| after | sift-mcp-5ef6081-triage-db-age | 1/1 | 1/1 | 3 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | sift-mcp-5ef6081 | 10 | 10/10 | 2.1 | 1.1 | 0.0 | 5.6 | success 10 |
| before | claude-opus-4-6 | sift-mcp-5ef6081 | 10 | 10/10 | 2.5 | 1.5 | 0.0 | 9.6 | success 10 |
| after | claude-haiku-4-5 | sift-mcp-5ef6081-triage-db-age | 10 | 10/10 | 2.0 | 1.0 | 0.0 | 6.2 | success 10 |
| after | claude-opus-4-6 | sift-mcp-5ef6081-triage-db-age | 10 | 10/10 | 3.0 | 2.0 | 0.0 | 11.2 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 0% | 0% | 100% |
| before | claude-opus-4-6 | 10 | 0% | 0% | 100% |
| after | claude-haiku-4-5 | 10 | 80% (0 to 100) | 80% (0 to 100) | 20% (0 to 100) |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | X10 |
| before | claude-opus-4-6 | X10 |
| after | claude-haiku-4-5 | F8 X2 |
| after | claude-opus-4-6 | F10 |
