**Issue identified**: The FS01 memory dump appears to be corrupted or truncated. 

Here's what happened:
- The ZIP was extracted to `/evidence/memory/WS07.raw` 
- The extracted file is **only 1 MB** (1,048,576 bytes) — far too small for a real memory capture
- Volatility 3 cannot parse it and is missing kernel symbol tables

**Possible causes:**
1. The ZIP file is incomplete or was extracted incorrectly
2. The FS01 memory capture failed or was only partially captured
3. The file may be corrupted

**To proceed, I need you to verify:**
- Does `${EVIDENCE}/memory/FS01-memory.zip` exist and have a reasonable file size (100 MB+)?
- Is this the correct memory dump file for FS01?
- Do you have an alternative or backup copy of the FS01 memory capture?

Once we have a valid memory dump, I can list the processes and flag suspicious activity. Can you verify the evidence file?
