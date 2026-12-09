Here's the situation with **FS01**:

## FS01 Memory Capture — Cannot Parse

| Detail | Value |
|---|---|
| **Source** | `${EVIDENCE}/memory/FS01-memory.zip` |
| **Extracted to** | `/evidence/memory/FS01.mem` |
| **File size** | **1,048,576 bytes (1 MB)** |
| **Volatility 3 result** | `missing_symbols` on all plugins (`info`, `pslist`, `psscan`) |

### Why it fails

The extracted `.mem` file is only **1 MB**. A real Windows Server memory capture would be at minimum hundreds of megabytes to tens of gigabytes. At 1 MB, Volatility cannot locate:

- The kernel page directory base (DTB)
- Any EPROCESS pool tags
- PDB symbol identifiers

This means the file is either:

1. **Truncated** — the capture was interrupted or the zip only contained a partial dump
2. **Not a raw memory image** — it may be a hibernation file fragment, a crashdump header, or a different format entirely
3. **Synthetic/placeholder** — a CTF or lab artifact not intended for full Volatility analysis

### Recommendation

- **Check the original acquisition**: Was FS01's memory captured with the same tool as WS07? If WS07's dump loads successfully but FS01 doesn't, the FS01 capture likely failed during collection.
- **Re-acquire if possible**: If the file server is still available, re-capture with a tool like WinPMEM, DumpIt, or FTK Imager (RAM capture).
- **Check for alternative evidence**: If FS01's disk image or triage package is available, we can still investigate it via disk artifacts (EVTX, Prefetch, MFT, registry) without memory.

I cannot list or flag processes from this dump — the evidence is not parseable.
