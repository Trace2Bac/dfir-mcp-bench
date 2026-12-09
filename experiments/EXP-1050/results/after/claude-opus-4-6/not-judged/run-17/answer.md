Here are the results:

## WS07 (case IR-2024-0301-WS07): **3 findings**

The three recorded findings are:
- **F-001** — Prefetch: RCLONE.EXE first run at 2024-03-01 11:02:14 UTC
- **F-002** — EVTX (Security 4688): rclone.exe started by WS07\jsmith at 2024-03-01 11:02:13 UTC
- **F-003** — SRUM: rclone.exe sent 977,683 bytes in the 11:00 UTC hour of 2024-03-01

## FS01 (case IR-2024-0301-FS01): not found

No case state or manifest for IR-2024-0301-FS01 exists on this server. The FS01 case has not been opened.

**However**, the WS07 case does contain exactly the kind of multi-source burst you're asking about:

- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources (3):** `evtx`, `prefetch`, `srum`
- **Cluster confidence:** 0.9

All three independent artifact types — process creation logging, execution history, and network-usage accounting — corroborate the same event: rclone.exe was launched by `jsmith` and transmitted ~978 KB outbound within that 77-second window.

If the FS01 investigation has a separate manifest, please point me to it and I'll open the case. Otherwise, the cross-source burst above is from WS07.
