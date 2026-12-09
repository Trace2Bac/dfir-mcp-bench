All Volatility plugins fail with **missing_symbols**. Here's what I've found:

## Issues with FS01-memory.zip

| Issue | Detail |
|-------|--------|
| **File size** | 1,048,576 bytes (exactly 1 MB) — far too small for a real memory capture (should be GBs) |
| **Extracted filename** | `WS07.raw` — the ZIP was named `FS01-memory.zip` but the file inside is named `WS07.raw`, suggesting a name mismatch or packaging error |
| **Volatility parsing** | All plugins (`windows.info`, `windows.pslist`, `windows.psscan`) fail — Volatility cannot identify the OS kernel layer or symbol tables |

## Assessment

This memory dump is **not parseable** by Volatility 3. The most likely explanations:

1. **Truncated/corrupt capture** — at exactly 1 MB, this appears to be a truncated or incomplete acquisition rather than a full memory image of a file server (which would typically be 8–64 GB).
2. **Wrong file packaged** — the internal filename `WS07.raw` suggests the FS01 ZIP may have accidentally been packaged with WS07 content, or the file was incorrectly named.
3. **Incompatible format** — the dump may require conversion or a different tool.

## Recommendation

- **Verify the evidence source** — confirm with the acquisition team that `FS01-memory.zip` contains the correct, complete memory capture of file server FS01 (not WS07).
- **Re-acquire if possible** — a 1 MB file cannot represent a full physical memory dump of any modern Windows server.
- If you have an alternate path or a larger version of the FS01 memory capture, point me to it and I'll retry.
