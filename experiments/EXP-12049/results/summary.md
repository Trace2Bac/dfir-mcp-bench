# EXP-12049

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | sift-kernel-ea51bec | 0/1 | 0/1 | 5 | 0 |
| after | sift-kernel-ea51bec-hash-lookup | 1/1 | 1/1 | 5 | 0 |

Model runs: the PoC's model question (M1) asked through Claude Code on each version. The reviews are the ModelPoC judgments, the judge rule and then every answer read: found = correct, false positive = misled. Runs that gave no answer, or did not call the tool the defect is in, have no verdict (review.yaml `not_judged`).

Model runs. Means are per run.

| label | model | variant | runs | reviewed | turns | tool calls | tool errors | seconds | end reasons |
|---|---|---|---|---|---|---|---|---|---|
| before | claude-haiku-4-5 | sift-kernel-ea51bec | 5 | 5/5 | 11.2 | 10.2 | 2.6 | 40.9 | success 5 |
| before | claude-opus-4-6 | sift-kernel-ea51bec | 10 | 10/10 | 11.4 | 10.4 | 4.3 | 83.8 | success 10 |
| after | claude-haiku-4-5 | sift-kernel-ea51bec-hash-lookup | 5 | 5/5 | 14.0 | 13.0 | 4.8 | 49.9 | success 5 |
| after | claude-opus-4-6 | sift-kernel-ea51bec-hash-lookup | 10 | 10/10 | 15.9 | 14.9 | 5.7 | 82.4 | success 10 |

Human review, on the scale mulder uses for its own runs: full match = found, detection = found or partial, false positives = contradicted claims stated as fact (inside or outside the questions), each over the number of questions. Mean of the reviewed runs, range in parentheses.

| label | model | reviewed runs | full match | detection | false positives |
|---|---|---|---|---|---|
| before | claude-haiku-4-5 | 5 | 0% | 0% | 40% (0 to 100) |
| before | claude-opus-4-6 | 10 | 0% | 0% | 0% |
| after | claude-haiku-4-5 | 5 | 100% | 100% | 0% |
| after | claude-opus-4-6 | 10 | 100% | 100% | 0% |

Verdicts per question (F found, P partial, M missed, X false positive; count of reviewed runs):

| label | model | M1 |
|---|---|---|
| before | claude-haiku-4-5 | M3 X2 |
| before | claude-opus-4-6 | M10 |
| after | claude-haiku-4-5 | F5 |
| after | claude-opus-4-6 | F10 |
