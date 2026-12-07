**Issue: The FS01 memory dump appears to be corrupted or incompatible.**

The extracted memory file is only **1 MB**, which is far too small for a real Windows memory dump (typically 512 MB to 16+ GB depending on installed RAM). Volatility 3 cannot:
- Detect the Windows kernel profile/version
- Enumerate processes via PsLst
- Scan for processes via pool-tag scanning (PsScan)

All attempts fail with `missing_symbols` errors, indicating Volatility cannot identify the kernel structure.

**Possible causes:**
1. The ZIP archive is corrupted or truncated
2. The dump file itself is incomplete or not a valid memory image
3. The extraction process failed partway through

**What I'd need to proceed:**
- Verify the original ZIP file integrity
- Check if there's a larger memory dump available, or
- Confirm this is an intentionally minimal test dump (if so, we may need to work with what tools can extract from such a small sample)

Can you verify the FS01 memory dump file is complete and not corrupted?
