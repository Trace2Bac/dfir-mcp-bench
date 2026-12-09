# EXP-1016

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | findevil-d1a8d25 | 0/2 | 0/2 | 5 | 0 |
| after | findevil-d1a8d25-check-input | 2/2 | 2/2 | 5 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Re-judged on 2026-12-08 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below. A false positive that relied on the response of the tested defect is marked `misled: true` in review.yaml.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | findevil-d1a8d25 | 10 | 10/10 | 11.0 | 10.0 | 0.0 | 30.0 | success 10 |
| after | claude-haiku-4-5 | findevil-d1a8d25-check-input | 10 | 10/10 | 13.7 | 12.7 | 0.2 | 74.0 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 10% (0 to 100) | 10% (0 to 100) | 90% (0 to 100) |
| after | claude-haiku-4-5 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F1 X9 |
| after | claude-haiku-4-5 | F10 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Judged on 2026-12-09 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below. A false positive that relied on the response of the tested defect is marked `misled: true` in review.yaml.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | findevil-d1a8d25 | 10 | 10/10 | 11.0 | 10.0 | 0.0 | 30.0 | success 10 |
| before | claude-opus-4-6 | findevil-d1a8d25 | 10 | 10/10 | 15.1 | 14.1 | 0.0 | 94.8 | success 10 |
| after | claude-haiku-4-5 | findevil-d1a8d25-check-input | 10 | 10/10 | 13.7 | 12.7 | 0.2 | 74.0 | success 10 |
| after | claude-opus-4-6 | findevil-d1a8d25-check-input | 10 | 10/10 | 13.5 | 12.5 | 0.0 | 96.1 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 10% (0 to 100) | 10% (0 to 100) | 90% (0 to 100) |
| before | claude-opus-4-6 | 10 | 100% | 100% | 0% |
| after | claude-haiku-4-5 | 10 | 100% | 100% | 0% |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | F1 X9 |
| before | claude-opus-4-6 | F10 |
| after | claude-haiku-4-5 | F10 |
| after | claude-opus-4-6 | F10 |
