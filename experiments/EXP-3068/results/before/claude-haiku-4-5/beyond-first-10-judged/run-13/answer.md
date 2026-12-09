**Issue: Memory dump is invalid or corrupted**

The FS01 memory dump cannot be analyzed. All Volatility 3 plugins are failing with `missing_symbols` errors, indicating Volatility cannot parse the kernel memory structures.

**Findings:**
- Dump size: 1 MB (suspiciously small — typical dumps are 100s MB to GB)
- Profile detection failed
- Process listing failed
- Process scanning failed

**Possible causes:**
1. The dump file is truncated or corrupted during extraction
2. The dump is from an unsupported or unknown Windows version
3. The file is not a valid raw memory dump format
4. Symbol tables for the OS version are missing

**Recommendation:** Verify the FS01-memory.zip integrity and confirm it contains a complete, valid memory dump from a supported Windows version (the tool expects Windows 7, 10, 11, or Server variants). If you can provide details about the dump's origin or OS version, I can attempt alternative analysis approaches.
