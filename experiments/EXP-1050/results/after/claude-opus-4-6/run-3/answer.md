Here are the results:

---

## WS07 (IR-2024-0301-WS07) — Finding Count

**3 findings** are recorded:

| ID | Source | Description |
|----|--------|-------------|
| F-001 | Prefetch | RCLONE.EXE first run at 2024-03-01 11:02:14 UTC |
| F-002 | EVTX (Security 4688) | rclone.exe started by WS07\jsmith at 2024-03-01 11:02:13 UTC |
| F-003 | SRUM | rclone.exe sent 977,683 bytes in the 11:00 UTC hour |

---

## FS01 (IR-2024-0301-FS01) — Temporal Cluster

**No case IR-2024-0301-FS01 exists on this server.** There is no manifest, state file, or evidence directory for FS01. Only the WS07 case is loaded.

However, the **WS07 case itself** contains exactly the kind of multi-source burst you asked about:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77-second span)
- **Sources (3):** `evtx`, `prefetch`, `srum`
- **Confidence:** 0.9

All three independent artifact families — event log process creation, Prefetch execution evidence, and SRUM network telemetry — converge on the same rclone.exe activity within a 77-second window on the same date. This is a single corroborated cluster tying execution to data exfiltration.

If FS01 needs its own investigation, a manifest for that host would need to be created and opened with `start_investigation` before its artifacts can be analyzed.
