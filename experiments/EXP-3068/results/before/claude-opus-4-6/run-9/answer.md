All Volatility 3 plugins fail with **missing_symbols** — Volatility cannot identify a valid Windows kernel in this dump. Here's why:

**Key observations:**

| Issue | Detail |
|-------|--------|
| **File size** | Only **1 MB** (1,048,576 bytes) — a real Windows memory dump is typically 2–64 GB |
| **Extracted filename** | The zip contained `WS07.raw`, not an FS01-named file — possibly a mislabeled or reused artifact |
| **Volatility result** | `PageMapScanner` and `PDB scanning` both completed but found no valid kernel structures to build a symbol table |

**Assessment:** The file `${EVIDENCE}/memory/FS01-memory.zip` does not contain a usable Windows memory image. At 1 MB it is far too small to contain the kernel page tables, EPROCESS structures, or PDB metadata that Volatility needs. This is either:

1. A **truncated/incomplete capture** — the acquisition was interrupted before meaningful data was written
2. A **placeholder/test file** — not a real memory dump
3. A **mislabeled artifact** — the zip content is named `WS07.raw`, suggesting it may have been packaged incorrectly

**Recommendation:** Before we can enumerate FS01's process list, we need a complete memory capture for that host. If a full-size FS01 memory image exists elsewhere in the evidence set, point me to it and I'll retry. Otherwise, this memory source is not forensically viable and we should pivot to disk-based analysis of FS01 if a disk image is available.
