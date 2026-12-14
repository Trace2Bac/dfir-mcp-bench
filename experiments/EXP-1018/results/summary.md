# EXP-1018

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | cyber-incident-triage-39e8509 | 0/1 | 0/2 | 3 | 0 |
| after | cyber-incident-triage-39e8509-sqlite-wal | 1/1 | 2/2 | 3 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. Judged on 2026-12-11 by reading each answer and its tool record. For each version and model, the first ten runs that could be judged, in the order they ran, are run-1 to run-10 (the original number is `original_run` in run.json); earlier runs that could not be judged are in not-judged/, runs after the tenth judged one in beyond-first-10-judged/, and neither is counted below.

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | cyber-incident-triage-39e8509 | 10 | 10/10 | 13.0 | 12.0 | 0.0 | 37.6 | success 10 |
| before | claude-opus-4-6 | cyber-incident-triage-39e8509 | 10 | 10/10 | 17.2 | 16.2 | 0.0 | 87.7 | success 10 |
| after | claude-haiku-4-5 | cyber-incident-triage-39e8509-sqlite-wal | 10 | 10/10 | 9.0 | 8.0 | 0.0 | 31.5 | success 10 |
| after | claude-opus-4-6 | cyber-incident-triage-39e8509-sqlite-wal | 10 | 10/10 | 8.3 | 7.3 | 0.0 | 38.1 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 0% | 10% (0 to 100) | 90% (0 to 100) |
| before | claude-opus-4-6 | 10 | 70% (0 to 100) | 70% (0 to 100) | 30% (0 to 100) |
| after | claude-haiku-4-5 | 10 | 50% (0 to 100) | 90% (0 to 100) | 10% (0 to 100) |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | P1 X9 |
| before | claude-opus-4-6 | F7 X3 |
| after | claude-haiku-4-5 | F5 P4 X1 |
| after | claude-opus-4-6 | F10 |
