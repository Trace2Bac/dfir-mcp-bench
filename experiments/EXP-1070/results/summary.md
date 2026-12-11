# EXP-1070

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | protocol-siftpp-ae5e7d5 | 0/2 | 0/2 | 4 | 0 |
| after | protocol-siftpp-ae5e7d5-rehash-run | 2/2 | 2/2 | 4 | 1 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Judged on 2026-12-10 and 2026-12-11 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | protocol-siftpp-ae5e7d5 | 10 | 10/10 | 5.0 | 4.0 | 0.0 | 12.4 | success 10 |
| after | claude-haiku-4-5 | protocol-siftpp-ae5e7d5-rehash-run | 10 | 10/10 | 4.4 | 3.4 | 1.0 | 10.9 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 100% | 100% | 0% |
| after | claude-haiku-4-5 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F10 |
| after | claude-haiku-4-5 | F10 |
