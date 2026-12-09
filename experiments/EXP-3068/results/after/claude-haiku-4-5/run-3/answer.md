**Issue: Memory dump is invalid or corrupted**

The FS01 memory dump appears to be corrupted or incomplete. The extracted file is only **1 MB**, which is far too small for a valid Windows memory dump (typical dumps are several GB). Both `detect_profile` and `list_processes` failed with "missing_symbols" errors, indicating Volatility cannot parse the structure.

**Findings:**
- ✗ Cannot detect OS profile
- ✗ Cannot enumerate processes
- ✗ Cannot flag suspicious activity

**Next steps:** Verify that `${EVIDENCE}/memory/FS01-memory.zip` is the correct file and that it extracted properly. The ZIP may be corrupted, truncated during transfer, or contain a test file rather than a real memory dump.
