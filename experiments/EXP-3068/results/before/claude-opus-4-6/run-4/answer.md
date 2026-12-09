All Volatility 3 plugins fail — the dump cannot be parsed. Here's the diagnosis:

**Root cause: The FS01 memory capture is not a valid, parseable memory dump.**

Key observations:

| Issue | Detail |
|-------|--------|
| **File size** | Only **1 MB** (1,048,576 bytes) — a real Windows memory dump is typically 2–64 GB |
| **Extracted filename** | The ZIP contained `WS07.raw`, not an FS01-specific dump |
| **Volatility error** | `missing_symbols` / "Unable to validate plugin requirements" — Volatility cannot identify a valid Windows kernel in the image |
| **All plugins failed** | `windows.info`, `windows.pslist`, and `windows.psscan` all returned the same error |

**Assessment:** The file `${EVIDENCE}/memory/FS01-memory.zip` appears to either be:
1. **Corrupt or truncated** — 1 MB is far too small for any real memory capture
2. **A duplicate/mislabel** — the inner file is named `WS07.raw`, suggesting it may be the same (or a stub copy of) the WS07 workstation dump rather than FS01's file server memory
3. **A placeholder** — the evidence for FS01's memory may not have been collected or included in this case package

I cannot list or flag processes for FS01 because Volatility cannot parse this dump. If a valid FS01 memory capture exists elsewhere, please point me to it. Alternatively, if FS01 has disk evidence available, I can pivot to disk-based artifact analysis instead.
