# EXP-3076

Scripted runs (the PoC's fixed tool calls, no model): the scenes of the defect gone from what the tools returned.

| label | variant | questions | facts | tool calls | tool errors |
|---|---|---|---|---|---|
| before | camel-63f4cb2 | 0/2 | 0/4 | 8 | 6 |
| after | camel-63f4cb2-audit-every-call | 2/2 | 4/4 | 8 | 6 |
