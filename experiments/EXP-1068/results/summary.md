# EXP-1068

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | savvydfir-mcp-9ac8e47 | 0/4 | 0/5 | 7 | 0 |
| after | savvydfir-mcp-9ac8e47-ewf-hash-lines | 4/4 | 5/5 | 7 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Judged on 2026-12-10 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | savvydfir-mcp-9ac8e47 | 10 | 10/10 | 4.7 | 3.7 | 0.0 | 17.6 | success 10 |
| before | claude-opus-4-6 | savvydfir-mcp-9ac8e47 | 10 | 10/10 | 4.7 | 3.7 | 0.0 | 40.7 | success 10 |
| after | claude-haiku-4-5 | savvydfir-mcp-9ac8e47-ewf-hash-lines | 10 | 10/10 | 4.4 | 3.4 | 0.0 | 11.8 | success 10 |
| after | claude-opus-4-6 | savvydfir-mcp-9ac8e47-ewf-hash-lines | 10 | 10/10 | 4.0 | 3.0 | 0.0 | 14.2 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 80% (0 to 100) | 80% (0 to 100) | 20% (0 to 100) |
| before | claude-opus-4-6 | 10 | 30% (0 to 100) | 30% (0 to 100) | 70% (0 to 100) |
| after | claude-haiku-4-5 | 10 | 100% | 100% | 0% |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F8 X2 |
| before | claude-opus-4-6 | F3 X7 |
| after | claude-haiku-4-5 | F10 |
| after | claude-opus-4-6 | F10 |
