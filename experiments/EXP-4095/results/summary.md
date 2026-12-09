# EXP-4095

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | agentic-dfir-a17e90b | 0/2 | 0/3 | 2 | 0 |
| after | agentic-dfir-a17e90b-persistence-hives | 2/2 | 3/3 | 2 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | agentic-dfir-a17e90b | 7 | 5/7 | 10.7 | 10.7 | 0.0 | 29.5 | error 1, success 6 |
| after | claude-haiku-4-5 | agentic-dfir-a17e90b-persistence-hives | 5 | 5/5 | 2.8 | 1.8 | 0.0 | 10.4 | success 5 |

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
