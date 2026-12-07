# EXP-1066

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | autopsy-cb3dacd | 0/2 | 0/3 | 9 | 0 |
| after | autopsy-cb3dacd-ingest-state | 2/2 | 3/3 | 9 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | autopsy-cb3dacd | 12 | 10/12 | 4.2 | 3.2 | 0.0 | 7.8 | success 12 |
| before | claude-opus-4-6 | autopsy-cb3dacd | 10 | 10/10 | 7.9 | 6.9 | 0.0 | 13.8 | success 10 |
| after | claude-haiku-4-5 | autopsy-cb3dacd-ingest-state | 10 | 10/10 | 5.2 | 4.2 | 0.1 | 9.8 | success 10 |
| after | claude-opus-4-6 | autopsy-cb3dacd-ingest-state | 10 | 10/10 | 17.1 | 16.1 | 1.0 | 46.9 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 10 | 0% | 0% | 100% |
| before | claude-opus-4-6 | 10 | 0% | 0% | 100% |
| after | claude-haiku-4-5 | 10 | 60% (0 to 100) | 60% (0 to 100) | 40% (0 to 100) |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | X10 |
| before | claude-opus-4-6 | X10 |
| after | claude-haiku-4-5 | F6 X4 |
| after | claude-opus-4-6 | F10 |
