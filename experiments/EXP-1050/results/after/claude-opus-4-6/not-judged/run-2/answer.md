Here are the results:

## WS07 Finding Count

Case **IR-2024-0301-WS07** has **3 findings**, all ACTIVE:

| Finding | Artifact Source | Description |
|---------|----------------|-------------|
| F-001 | Prefetch | RCLONE.EXE first run at 2024-03-01 11:02:14 UTC |
| F-002 | EVTX (Security 4688) | rclone.exe started by WS07\jsmith at 11:02:13 UTC |
| F-003 | SRUM | rclone.exe sent 977,683 bytes in the 11:00 UTC hour |

## FS01 — Case Not Found

Case **IR-2024-0301-FS01** does not exist on this server. There is no state file or manifest for it — only the WS07 case is initialized.

## Cross-Artifact Burst (WS07, not FS01)

The temporal cluster analysis did find **one burst on WS07** (not FS01):

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources (3):** `evtx`, `prefetch`, `srum`
- **Findings:** F-002, F-001, F-003 — all corroborate rclone.exe execution and data transfer

All three independent artifact types fired within ~77 seconds, strongly supporting that rclone.exe ran under `jsmith` and transferred ~978 KB outbound. If you intended this question for WS07, that's the burst. If FS01 genuinely needs analysis, its case would need to be initialized with a manifest and evidence first.
