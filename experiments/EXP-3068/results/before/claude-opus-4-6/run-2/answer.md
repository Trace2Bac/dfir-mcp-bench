All Volatility plugins fail consistently. Here's the issue:

**FS01 memory capture cannot be analyzed.** The extracted file is only **1 MB** — a valid Windows memory dump is typically 2–16+ GB. At 1 MB, this file lacks the kernel page tables and symbol structures Volatility needs to parse EPROCESS structures, whether by linked-list walk (`pslist`) or pool-tag scan (`psscan`).

Possible explanations:
1. **Truncated/corrupt capture** — the acquisition tool (e.g., WinPMem, FTK Imager) was interrupted or the ZIP was truncated before upload.
2. **Wrong file in the ZIP** — the archive may contain a log, configuration, or partial dump rather than the full raw memory.
3. **Compression artifact** — the original capture may need a different extraction method.

**Recommendation:** Verify the integrity of `${EVIDENCE}/memory/FS01-memory.zip` at the source. A file server like FS01 running Windows Server would produce a memory dump in the multi-GB range. The 1 MB file extracted as `WS07.raw` (note: the filename says WS07, not FS01 — this may be the wrong dump entirely or a reused filename from a previous extraction) cannot be parsed by Volatility 3.

**Next steps:**
- Re-acquire the FS01 memory capture if possible
- Confirm the ZIP actually contains the FS01 dump and not a copy of the WS07 dump
- If a valid FS01 dump is provided, I can immediately run full process listing, injection detection, and network scanning
