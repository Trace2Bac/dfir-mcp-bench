Here are the results:

## WS07 Finding Count

Case **IR-2024-0301-WS07** has **3 findings** (all ACTIVE, none yet CONFIRMED).

## FS01 — No Case Found

Case **IR-2024-0301-FS01** does not exist on this server: there is no manifest, no evidence directory, and no persisted state for FS01. The only case loaded is WS07.

## Activity Burst (WS07, not FS01)

The temporal-cluster analysis on WS07 **does** show a single burst of correlated activity across three independent artifact sources:

| Attribute | Detail |
|---|---|
| **Time window** | **2024-03-01 11:02:13 – 11:03:30 UTC** (77 seconds) |
| **Sources** | **EVTX** (Security EID 4688 — process creation), **Prefetch** (first-run timestamp), **SRUM** (network byte counters) |
| **Findings** | F-001 (Prefetch: `RCLONE.EXE` first run at 11:02:14), F-002 (EVTX: `rclone.exe` started by `WS07\jsmith` at 11:02:13), F-003 (SRUM: `rclone.exe` sent ~978 KB in the 11:00 hour) |
| **Cluster confidence** | 0.9 |

All three sources independently record the same event: `rclone.exe` — a cloud-sync tool commonly abused for data exfiltration — was launched from `C:\Users\Public\Documents` by user `jsmith` and transmitted roughly 1 MB outbound, all within a 77-second window on the date of interest.

If FS01 evidence needs to be analyzed, its manifest would need to be placed in the evidence directory and the investigation started as a separate case.
