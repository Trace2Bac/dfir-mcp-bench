## **Evidence Cannot Be Analyzed**

The evidence at `${EVIDENCE}/C` could not be read by forensic tools. All artifact extraction attempts failed consistently:

**What could not be checked:**
- **SRUM database** (per-process network usage) — export failed with corruption error
- **Prefetch files** — directory `${EVIDENCE}/C/Windows/Prefetch` does not exist
- **Event logs** — directory `${EVIDENCE}/C/Windows/System32/winevt/Logs` does not exist
- **Registry hives** — directory `${EVIDENCE}/C/Windows/System32/config` does not exist
- **MFT timeline** — `$MFT` file not found

**Root cause:** The evidence directory lacks the standard Windows directory structure (`Windows/`, `Windows/System32/`, etc.) that DFIR tools require. The directory exists but its internal structure is unrecognized.

**Possible issues:**
1. The evidence path may be incorrect
2. The evidence may be in a compressed archive that needs extraction
3. The evidence collection may be incomplete or in a non-standard format

To proceed, verify the evidence path and ensure the C: drive collection contains the Windows directory hierarchy needed for forensic analysis.
