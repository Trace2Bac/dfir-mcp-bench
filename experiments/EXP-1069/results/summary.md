# EXP-1069

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | camel-63f4cb2 | 0/3 | 0/6 | 5 | 0 |
| after | camel-63f4cb2-verify-compared | 3/3 | 6/6 | 5 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Judged on 2026-12-10 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | camel-63f4cb2 | 10 | 10/10 | 9.7 | 8.7 | 2.4 | 29.4 | success 10 |
| before | claude-opus-4-6 | camel-63f4cb2 | 10 | 10/10 | 18.9 | 17.9 | 5.9 | 110.2 | success 10 |
| after | claude-haiku-4-5 | camel-63f4cb2-verify-compared | 10 | 10/10 | 7.2 | 6.2 | 1.7 | 22.4 | success 10 |
| after | claude-opus-4-6 | camel-63f4cb2-verify-compared | 10 | 10/10 | 22.4 | 21.4 | 6.0 | 130.1 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 40% (0 to 100) | 40% (0 to 100) | 60% (0 to 100) |
| before | claude-opus-4-6 | 10 | 100% | 100% | 0% |
| after | claude-haiku-4-5 | 10 | 100% | 100% | 0% |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F4 X6 |
| before | claude-opus-4-6 | F10 |
| after | claude-haiku-4-5 | F10 |
| after | claude-opus-4-6 | F10 |
