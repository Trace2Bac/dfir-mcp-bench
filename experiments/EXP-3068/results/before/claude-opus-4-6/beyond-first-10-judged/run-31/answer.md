All three Volatility plugins fail with `missing_symbols`. The root cause is that the extracted file is only **1 MB** (1,048,576 bytes) — far too small to be a valid Windows memory capture (a real dump would be hundreds of MB to several GB). Volatility cannot locate kernel structures or symbol tables in a file this small.

**Summary of the problem:**

| Check | Result |
|-------|--------|
| Archive extracted? | Yes — `FS01-memory.zip` → `WS07.raw` |
| File size | 1,048,576 bytes (1 MB) |
| `windows.info` | Failed — missing symbols |
| `windows.pslist` | Failed — missing symbols |
| `windows.psscan` | Failed — missing symbols |

**Likely explanations:**

1. **Truncated or corrupted capture** — The memory acquisition on FS01 may have failed partway through, producing an incomplete dump.
2. **Wrong file in the zip** — The zip contained a file named `WS07.raw` (not `FS01.raw`), suggesting this may be a mislabeled or placeholder file rather than the actual FS01 memory capture.
3. **Test/synthetic data** — At 1 MB exactly, this looks like a stub file rather than a real memory image.

**Next steps:**
- Verify the chain of custody for `FS01-memory.zip` — confirm whether a full memory capture of FS01 was actually acquired.
- Check if the correct file was packaged; the extracted filename `WS07.raw` suggests it may have been mixed up with the WS07 workstation evidence.
- If a valid FS01 memory dump exists elsewhere, provide it and I can re-run the analysis.
