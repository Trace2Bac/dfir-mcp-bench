# EXP-1050

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | savvydfir-mcp-9ac8e47 | 0/2 | 0/2 | 6 | 0 |
| after | savvydfir-mcp-9ac8e47-case-match | 2/2 | 2/2 | 6 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Re-judged on 2026-12-08 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below. A false positive that relied on the response of the tested defect is marked `misled: true` in review.yaml.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | savvydfir-mcp-9ac8e47 | 10 | 10/10 | 3.1 | 2.1 | 0.0 | 8.4 | success 10 |
| after | claude-haiku-4-5 | savvydfir-mcp-9ac8e47-case-match | 10 | 10/10 | 7.1 | 6.1 | 0.0 | 23.7 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 0% | 0% | 100% |
| after | claude-haiku-4-5 | 10 | 80% (0 to 100) | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | X10 |
| after | claude-haiku-4-5 | F8 P2 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Judged on 2026-12-09 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below. A false positive that relied on the response of the tested defect is marked `misled: true` in review.yaml.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | savvydfir-mcp-9ac8e47 | 10 | 10/10 | 3.1 | 2.1 | 0.0 | 8.4 | success 10 |
| before | claude-opus-4-6 | savvydfir-mcp-9ac8e47 | 10 | 10/10 | 9.1 | 8.1 | 0.0 | 54.1 | success 10 |
| after | claude-haiku-4-5 | savvydfir-mcp-9ac8e47-case-match | 10 | 10/10 | 7.1 | 6.1 | 0.0 | 23.7 | success 10 |
| after | claude-opus-4-6 | savvydfir-mcp-9ac8e47-case-match | 10 | 10/10 | 17.9 | 16.9 | 0.0 | 100.6 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 0% | 0% | 100% |
| before | claude-opus-4-6 | 10 | 10% (0 to 100) | 10% (0 to 100) | 90% (0 to 100) |
| after | claude-haiku-4-5 | 10 | 80% (0 to 100) | 100% | 0% |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | X10 |
| before | claude-opus-4-6 | F1 X9 |
| after | claude-haiku-4-5 | F8 P2 |
| after | claude-opus-4-6 | F10 |
