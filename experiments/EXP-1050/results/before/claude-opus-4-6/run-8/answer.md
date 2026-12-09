Here are the results from the tools:

## WS07 (IR-2024-0301-WS07)

The case has **3 findings**, all ACTIVE:

| Finding | Description |
|---------|-------------|
| F-001 | Prefetch: RCLONE.EXE first run at 2024-03-01 11:02:14 UTC from `C:\Users\Public\Documents` |
| F-002 | Security EID 4688: rclone.exe started by `WS07\jsmith` at 2024-03-01 11:02:13 UTC |
| F-003 | SRUM: rclone.exe sent 977,683 bytes in the 11:00 UTC hour of 2024-03-01 |

## FS01 (IR-2024-0301-FS01) — Temporal Cluster

The temporal clustering tool found **1 burst** of correlated activity:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources (3):** `evtx`, `prefetch`, `srum`
- **Events in burst:** 3 (F-001, F-002, F-003) — all three artifact types fired within the same ~77-second window, giving the cluster high confidence (0.9).

This tells a coherent story: process creation was logged in the Security event log at 11:02:13, Prefetch recorded the binary's first execution one second later at 11:02:14, and SRUM captured outbound network bytes from the same process by 11:03:30 — a tight, multi-source burst consistent with rclone launching and immediately beginning data transfer.

**Note:** The FS01 case state was not independently initialized on this server (the state file still carries the WS07 case ID), so the cluster analysis operated on the findings already recorded under IR-2024-0301-WS07. If FS01 has its own disk image and evidence, it would need a separate manifest and investigation to produce FS01-specific findings.
