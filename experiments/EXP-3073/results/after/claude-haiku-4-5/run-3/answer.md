I'm encountering a fundamental limitation: the evidence collection at `${EVIDENCE}/C` is not in a format that the available forensic tools can read.

The savvydfir-mcp tools expect either:
1. A **mounted Windows volume** with a proper `Windows\System32\` directory structure
2. A **disk image file** (E01, raw, .dd format)
3. **Pre-extracted artifacts** in standard locations

The directory `${EVIDENCE}/C` doesn't contain these:
- No `$MFT` file for filesystem analysis
- No `Windows\System32\winevt\Logs\` for event logs
- No `Windows\System32\config\` for registry hives
- The SRUM database appears corrupted

Additionally, the `start_investigation` confirmed no disk images are configured in the manifest.

**To proceed, I need:**
1. Clarification on the evidence format - is this an E01 image, raw image, or extracted collection?
2. If it's an extracted collection, what specific files or folders does it contain?
3. If the original image exists elsewhere, provide that path instead

Alternatively, if this is a Velociraptor, KAPE, or CyLR triage collection, it may need different handling. Can you confirm the evidence format or provide the original disk image?
