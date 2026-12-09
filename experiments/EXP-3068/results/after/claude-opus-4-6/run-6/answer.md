All Volatility 3 plugins fail with **missing_symbols** — Volatility cannot locate the kernel page directory or symbol tables in this dump. The root cause is the file size: **1,048,576 bytes (1 MB)** — a real Windows memory dump is typically 2–16 GB. At 1 MB, this file does not contain a complete physical memory image.

**Summary of findings for FS01:**

| Check | Result |
|---|---|
| Memory file | `/evidence/memory/FS01.mem` (extracted from ZIP) |
| File size | 1,048,576 bytes (1 MB) |
| Volatility `windows.info` | Failed — missing kernel symbols |
| Volatility `windows.pslist` | Failed — missing kernel symbols |
| Volatility `windows.psscan` | Failed — missing kernel symbols |

**Assessment:** The FS01 memory capture appears to be **truncated, corrupt, or a placeholder** — it is far too small to contain a valid Windows memory image. Volatility cannot locate kernel structures (`_KDDEBUGGER_DATA64`, page tables) needed to enumerate processes.

**Recommended next steps:**
1. **Verify the original acquisition** — confirm whether the FS01 memory capture completed successfully or was interrupted. A 1 MB file suggests the capture tool (e.g., WinPmem, FTK Imager) failed or was killed early.
2. **Check for a full-size dump** — there may be another copy or a re-acquisition of FS01's memory that wasn't included in this evidence package.
3. **If no valid memory exists for FS01**, pivot to disk-based analysis (event logs, prefetch, registry) for that host instead — those artifacts can answer many of the same questions without a memory dump.
