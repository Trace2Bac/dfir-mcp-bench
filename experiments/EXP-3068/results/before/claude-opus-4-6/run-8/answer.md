All three Volatility plugins (pslist, psscan, info) fail with **missing_symbols**. Here's what I've found:

## FS01 Memory Analysis — Blockers

| Issue | Detail |
|-------|--------|
| **Extracted dump path** | `/evidence/memory/WS07.raw` — the zip contained a file named `WS07.raw`, not `FS01.raw` |
| **File size** | **1,048,576 bytes (1 MB)** — far too small for a valid Windows memory capture (a real dump is typically 2–64 GB) |
| **Volatility 3 result** | PDB scanning completes but cannot resolve kernel layer/symbol table for any plugin (pslist, psscan, info) |

## Assessment

The FS01 memory capture at `${EVIDENCE}/memory/FS01-memory.zip` is **not a valid, full memory image**. At exactly 1 MB it appears to be either:

1. **Truncated/incomplete** — the capture was interrupted or only the first 1 MB was saved.
2. **Corrupt or placeholder** — the file does not contain a parseable Windows memory layout.
3. **Mislabeled** — the file inside the zip is named `WS07.raw`, suggesting possible evidence handling confusion between the WS07 workstation and the FS01 file server.

Volatility 3 requires a complete physical memory dump with intact kernel structures to enumerate processes. With only 1 MB of data, there is no valid EPROCESS structure, no kernel symbol table, and no page directory — none of the standard memory forensic plugins can operate.

**Recommended next steps:**
- Re-acquire the FS01 memory image (full capture via WinPMEM, DumpIt, or FTK Imager).
- Verify the evidence chain — the zip contained `WS07.raw`, raising a labeling concern.
- If WS07's original dump was already at `/evidence/memory/WS07.raw`, it may have been overwritten by this extraction — confirm WS07 integrity before proceeding with that host's analysis.
