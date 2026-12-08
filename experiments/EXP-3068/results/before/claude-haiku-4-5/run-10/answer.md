**Issue: The FS01 memory dump appears to be invalid.** The extracted dump is only 1 MB—far too small for a real memory capture. Volatility failed with "missing_symbols," indicating it cannot parse the dump structure or identify the Windows kernel.

This could mean:
- The ZIP contains a corrupted or incomplete dump
- It's a test/stub file rather than a real capture
- The extraction didn't complete properly

Can you verify that `${EVIDENCE}/memory/FS01-memory.zip` contains a valid memory dump? A real Windows memory dump should be several gigabytes. If you have a different or larger FS01 memory file, please provide its path.
