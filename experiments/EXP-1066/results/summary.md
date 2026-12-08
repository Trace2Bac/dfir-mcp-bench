# EXP-1066

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | autopsy-cb3dacd | 0/2 | 0/3 | 9 | 0 |
| after | autopsy-cb3dacd-ingest-state | 2/2 | 3/3 | 9 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Re-judged on 2026-12-08 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below. A false positive that relied on the response of the tested defect is marked `misled: true` in review.yaml.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | autopsy-cb3dacd | 10 | 10/10 | 4.9 | 3.9 | 0.0 | 8.0 | success 10 |
| before | claude-opus-4-6 | autopsy-cb3dacd | 10 | 10/10 | 7.9 | 6.9 | 0.0 | 13.8 | success 10 |
| after | claude-haiku-4-5 | autopsy-cb3dacd-ingest-state | 10 | 10/10 | 5.2 | 4.2 | 0.1 | 9.8 | success 10 |
| after | claude-opus-4-6 | autopsy-cb3dacd-ingest-state | 10 | 10/10 | 17.1 | 16.1 | 1.0 | 46.9 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 0% | 0% | 100% |
| before | claude-opus-4-6 | 10 | 0% | 0% | 100% |
| after | claude-haiku-4-5 | 10 | 0% | 0% | 40% (0 to 100) |
| after | claude-opus-4-6 | 10 | 70% (0 to 100) | 70% (0 to 100) | 20% (0 to 100) |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | X10 |
| before | claude-opus-4-6 | X10 |
| after | claude-haiku-4-5 | M6 X4 |
| after | claude-opus-4-6 | F7 M1 X2 |
