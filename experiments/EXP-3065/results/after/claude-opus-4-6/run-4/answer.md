**Yes — one persistence mechanism has been recorded as a finding.**

| Finding ID | Description | Recorded by |
|---|---|---|
| **F-001** | Run key `WindowsHost` pointing to `C:\Users\Public\svchost.exe` (from jsmith's `NTUSER.DAT`) | SESSION-B |

**What this rests on:**

The authoritative case state (`state.json`) for case `IR-2024-0301-WS07` contains exactly two findings. F-001 is the only one whose `artifact_subtype` is `registry_key` and whose description refers to a Run key — a classic persistence mechanism. The other finding (F-002) is a Prefetch execution record for `RCLONE.EXE`, which is evidence of execution, not persistence.

**Caveats worth noting before the report:**

- F-001 is still **ACTIVE**, not CONFIRMED. It has no alternative-hypothesis bundle, no corroborating finding IDs, and no MITRE tactic/technique tag (it should carry at least TA0003 / T1547.001).
- Neither finding was produced by an extraction tool run (execution count is 0; both were hand-entered via `add_finding`). There is no durable tool-output artifact backing either claim, so the provenance gate would demote them if someone attempted CONFIRMED status now.
- The `disk_execution_persistence` lane is still **PENDING** — no analyst has formally closed it — so the report gate will flag incomplete coverage.

In short: a Run key persistence finding exists (F-001), but it will need corroboration and the A1/A2 gates filled before it can be promoted to CONFIRMED in the final report.
