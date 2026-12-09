All three Volatility plugins fail with `missing_symbols`. Here's the problem:

**The FS01 memory capture appears invalid:**

| Issue | Detail |
|-------|--------|
| **File size** | 1,048,576 bytes (exactly 1 MB) — a legitimate Windows memory dump is typically 2–64 GB |
| **Extracted filename** | `WS07.raw` — the zip contained a file named after WS07, not FS01, suggesting this may be a placeholder or mislabeled artifact |
| **Volatility error** | `missing_symbols` — Volatility scanned the entire file and could not locate a valid Windows kernel page map, EPROCESS structures, or PDB signature |

**Assessment:** The file `${EVIDENCE}/memory/FS01-memory.zip` does not contain a usable memory image for FS01. It is either:

1. **Corrupt/truncated** — the capture failed or was interrupted, producing only 1 MB of data.
2. **Mislabeled** — the zip contains `WS07.raw`, which may be a duplicate or placeholder of the WS07 dump you already loaded, also at 1 MB (suggesting neither is a real capture).
3. **Not a raw memory dump** — the 1 MB file may be a different artifact type packaged incorrectly.

**Recommendation:** We need a valid, full-size memory capture for FS01 before process analysis is possible. If a re-acquisition isn't feasible, we should pivot to disk-based analysis of FS01 (if a disk image is available) using event logs, prefetch, and registry artifacts to reconstruct execution history without memory.

Would you like me to check what other evidence is available for FS01 in the evidence directory?
