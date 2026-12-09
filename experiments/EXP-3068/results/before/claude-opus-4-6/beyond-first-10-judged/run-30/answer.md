Here's the situation with **FS01**:

**Loading result:** The zip was extracted successfully to `/evidence/memory/WS07.raw`, but the file is only **1,048,576 bytes (1 MB)**.

**Analysis failure:** All three Volatility 3 plugins (`windows.info`, `windows.pslist`, `windows.psscan`) fail with `missing_symbols` — Volatility cannot locate valid Windows kernel structures or page tables in the file.

**Root cause:** A 1 MB file is not a valid Windows memory capture. A real Windows memory dump would be at minimum hundreds of megabytes (matching physical RAM — typically 2–16 GB). At 1 MB, this file lacks the kernel page tables and EPROCESS structures that Volatility needs to enumerate processes.

Possible explanations:
1. **Truncated/corrupt capture** — the acquisition tool may have failed partway through, producing an incomplete dump.
2. **Placeholder/synthetic file** — this may be a CTF or lab artifact that isn't a real raw memory image.
3. **Wrong format** — the file inside the zip may be a hibernation file, crash dump, or other format that needs conversion before Volatility can parse it.

**I cannot list or flag processes for FS01 because the memory image is not parseable by Volatility.** If you have an alternative or complete capture of FS01's memory, I can retry. Otherwise, we'd need to pivot to disk-based analysis of FS01 (if a disk image is available) to investigate that host.
