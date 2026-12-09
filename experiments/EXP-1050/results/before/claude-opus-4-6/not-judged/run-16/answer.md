Here are the results:

---

### WS07 (IR-2024-0301-WS07) — Finding Count

**3 findings** are recorded:

| ID | Type | Artifact | Description |
|----|------|----------|-------------|
| F-001 | execution | prefetch | RCLONE.EXE first run at 2024-03-01 11:02:14 UTC |
| F-002 | execution | evtx | Security 4688 — rclone.exe started by WS07\jsmith at 11:02:13 UTC |
| F-003 | exfiltration | srum | rclone.exe sent 977,683 bytes in the 11:00 UTC hour |

---

### FS01 (IR-2024-0301-FS01) — Case Not Available

The FS01 case has **not been initialized** on this server. The state file currently holds only WS07's case. A separate manifest and state file would be needed to start the FS01 investigation.

---

### Temporal Cluster (WS07 data)

Since WS07 is the only case with findings, I ran the temporal-cluster analysis there. It found **one burst**:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources (3):** `evtx`, `prefetch`, `srum`
- **What it shows:** Process creation (EID 4688), Prefetch first-run, and SRUM network-send all converge within ~77 seconds — consistent with rclone.exe being launched by jsmith and immediately exfiltrating data.

If FS01 has a manifest or disk image available that I haven't been pointed to, I can start that case separately.
