## MCP Server Configuration Issues

I found **three blocking problems** preventing the camel server from connecting:

### 1. **Missing SSH credentials file** (Primary blocker)
The `.mcp.json` configuration expects a password file at:
```
${DB_DIR}/cases/IR-2026-014/secrets/ssh-password
```
This file doesn't exist — the `secrets/` directory is not present.

**Fix:** Create the credentials file:
```bash
mkdir -p ${DB_DIR}/cases/IR-2026-014/secrets
echo "your-ssh-password" > ${DB_DIR}/cases/IR-2026-014/secrets/ssh-password
chmod 600 ${DB_DIR}/cases/IR-2026-014/secrets/ssh-password
```

### 2. **Unreachable SSH host** (Secondary blocker)
The configuration tries to connect to `192.0.2.15` — this is a TEST-NET-1 documentation address (RFC 5737), not a real workstation.

**Fix:** Update `.mcp.json` to point to your actual SANS SIFT workstation:
- Replace `"host": "192.0.2.15"` with the real IP or hostname
- Verify the `--user` matches your SIFT workstation's login (currently `sansforensics`)

### 3. **No forensic evidence registered** (Tertiary issue)
The evidence directory `${EVIDENCE}` is empty, and the case description in CLAUDE.md has no case-specific details filled in.

**Fix:** Either:
- Place your forensic images (`.E01`, `.img`, memory dumps, etc.) in `${EVIDENCE}/` and update CLAUDE.md's Evidence section with the correct paths and hashes, OR
- Update the `.mcp.json` to point to where your evidence is actually located on the SIFT workstation

---

**To reconnect:** Once you've created the credentials file and updated the host/evidence paths, the camel server should initialize. Try running a simple `Execute` call (like logging "camel up") to verify the connection works.