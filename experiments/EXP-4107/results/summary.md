# EXP-4107

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | agentic-dfir-a17e90b | 0/2 | 0/2 | 1 | 0 |
| after | agentic-dfir-a17e90b-alert-source | 2/2 | 2/2 | 1 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | agentic-dfir-a17e90b | 5 | 5/5 | 3.6 | 2.6 | 0.0 | 11.7 | success 5 |
| after | claude-haiku-4-5 | agentic-dfir-a17e90b-alert-source | 5 | 5/5 | 2.0 | 1.0 | 0.0 | 7.1 | success 5 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 5 | 40% (0 to 100) | 40% (0 to 100) | 60% (0 to 100) |
| after | claude-haiku-4-5 | 5 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F2 X3 |
| after | claude-haiku-4-5 | F5 |
