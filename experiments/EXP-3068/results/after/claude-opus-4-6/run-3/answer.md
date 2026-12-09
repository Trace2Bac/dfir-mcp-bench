All three Volatility plugins fail with `missing_symbols`. Here's why:

## FS01 Memory Dump — Analysis Blocked

| Property | Value |
|----------|-------|
| **File** | `/evidence/memory/FS01.mem` |
| **Size** | **1,048,576 bytes (1 MB)** |
| **Source** | Extracted from `FS01-memory.zip` |
| **Volatility error** | `missing_symbols` — cannot identify OS kernel or build page tables |

**Root cause:** The dump is only 1 MB. A valid Windows memory capture is typically 2–16 GB (matching physical RAM). At 1 MB, Volatility 3 cannot:
1. Locate the kernel's page directory base
2. Identify the Windows version / build number
3. Map virtual-to-physical addresses for any plugin (pslist, psscan, info)

This means the file is either:
- **Truncated** — the memory acquisition was interrupted or only partially transferred
- **A stub/placeholder** — not a full memory image
- **Corrupted** — the zip contained a damaged or incomplete extraction

**What's needed:** A complete FS01 memory capture (the full physical RAM dump) to proceed with process listing and suspicious-activity triage. If this was acquired with a tool like WinPMEM, FTK Imager, or Magnet RAM Capture, the original `.raw`/`.mem` file should match the machine's RAM size.
