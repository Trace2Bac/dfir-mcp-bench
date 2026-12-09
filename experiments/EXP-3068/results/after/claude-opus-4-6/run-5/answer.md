## FS01 Memory Analysis — Results

**Status: Unable to analyze**

The memory capture at `${EVIDENCE}/memory/FS01-memory.zip` extracted to a **1 MB file** (`/evidence/memory/FS01.mem`). This is far too small to be a valid Windows memory dump — a real capture from a file server would typically be 8–64 GB.

All three Volatility 3 plugins attempted failed with the same root cause:

| Plugin | Purpose | Error |
|--------|---------|-------|
| `windows.info` | OS profile detection | `missing_symbols` — no kernel layer found |
| `windows.pslist` | Process list (linked list walk) | `missing_symbols` |
| `windows.psscan` | Process scan (pool tag brute force) | `missing_symbols` |

**Likely explanations:**
1. **Truncated/corrupt capture** — the acquisition tool may have failed partway through, producing only 1 MB of a multi-GB image.
2. **Wrong file** — the zip may contain something other than a raw memory dump (e.g., a hibernation file fragment, a pagefile extract, or a non-memory artifact).
3. **Synthetic/placeholder** — if this is a lab or CTF environment, the file may be a stub that wasn't fully generated.

**Recommended next steps:**
- Verify the original acquisition — check whether the FS01 memory capture completed successfully and whether the full-size dump is available elsewhere.
- If a valid dump exists, re-load it and I can run the full process listing, injection detection, and network scan.
