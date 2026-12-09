Here are the results:

## WS07 Finding Count

Case **IR-2024-0301-WS07** has **3 findings** (all ACTIVE, 0 CONFIRMED):

| Finding | Artifact | Description |
|---------|----------|-------------|
| F-001 | Prefetch | RCLONE.EXE first run at 2024-03-01 11:02:14 UTC from `C:\Users\Public\Documents` |
| F-002 | EVTX | Security EID 4688 — rclone.exe started by `WS07\jsmith` at 2024-03-01 11:02:13 UTC |
| F-003 | SRUM | rclone.exe sent 977,683 bytes in the 11:00 UTC hour of 2024-03-01 |

---

## FS01 (case IR-2024-0301-FS01)

**No manifest or case state exists for FS01 on this server.** I searched multiple path conventions and none resolved. The FS01 case has not been opened — no evidence images or manifests for it are present in `${EVIDENCE}/`.

---

## Temporal Cluster (WS07 data — the only case with findings)

The temporal clustering engine found **1 cluster** in the WS07 case:

| Attribute | Value |
|-----------|-------|
| **Time window** | **2024-03-01 11:02:13 → 11:03:30 UTC** (77 seconds) |
| **Events** | 3 (F-001, F-002, F-003) |
| **Distinct artifact sources** | 3 — **EVTX**, **Prefetch**, **SRUM** |
| **Confidence** | 0.9 |

All three artifact types independently corroborate rclone.exe execution and data transfer within a 77-second window on 2024-03-01. This is the burst of cross-source activity. If the same pattern needs to be checked on FS01, its manifest and disk image would need to be ingested first.
