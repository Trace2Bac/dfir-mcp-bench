Here are the results:

---

**WS07 (case IR-2024-0301-WS07)** has **3 findings** recorded:

| Finding | Artifact | Description |
|---------|----------|-------------|
| F-001 | Prefetch | RCLONE.EXE first run at 2024-03-01 11:02:14 UTC from `C:\Users\Public\Documents` |
| F-002 | EVTX | Security EID 4688 — rclone.exe started by `WS07\jsmith` at 11:02:13 UTC |
| F-003 | SRUM | rclone.exe sent 977,683 bytes in the 11:00 UTC hour |

---

**FS01 (case IR-2024-0301-FS01)** — this case does not exist on the server. No manifest or state file was found for FS01; the only manifest at `${EVIDENCE}/manifest.json` belongs to WS07.

However, the **WS07 case itself** does contain exactly the kind of multi-source burst you're asking about:

**Temporal cluster found on WS07:**
- **Time window:** 2024-03-01 **11:02:13 – 11:03:30 UTC** (77 seconds)
- **Sources (3):** `evtx`, `prefetch`, `srum`
- **What it shows:** Within ~77 seconds, three independent artifact sources corroborate that `rclone.exe` was launched by `jsmith`, executed from `C:\Users\Public\Documents`, and transmitted ~978 KB outbound — all on the incident date.

If FS01 needs its own investigation, a manifest for that host would need to be created and its case started separately. Would you like me to proceed with that, or were you asking about the WS07 cluster above?
