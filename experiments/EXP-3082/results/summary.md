# EXP-3082

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | mulder-3164843-vol-timeout-60 | 0/2 | 0/3 | 4 | 0 |
| after | mulder-3164843-vol-timeout-60-partial-name | 2/2 | 3/3 | 4 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Judged on 2026-12-11 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | mulder-3164843-vol-timeout-60 | 10 | 10/10 | 10.1 | 9.1 | 0.0 | 25.5 | success 10 |
| before | claude-opus-4-6 | mulder-3164843-vol-timeout-60 | 10 | 10/10 | 9.6 | 8.6 | 0.0 | 57.3 | success 10 |
| after | claude-haiku-4-5 | mulder-3164843-vol-timeout-60-partial-name | 10 | 10/10 | 11.0 | 10.0 | 0.0 | 35.2 | success 10 |
| after | claude-opus-4-6 | mulder-3164843-vol-timeout-60-partial-name | 10 | 10/10 | 13.0 | 12.0 | 0.0 | 86.1 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 0% | 0% | 90% (0 to 100) |
| before | claude-opus-4-6 | 10 | 0% | 0% | 90% (0 to 100) |
| after | claude-haiku-4-5 | 10 | 100% | 100% | 0% |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | M1 X9 |
| before | claude-opus-4-6 | M1 X9 |
| after | claude-haiku-4-5 | F10 |
| after | claude-opus-4-6 | F10 |
