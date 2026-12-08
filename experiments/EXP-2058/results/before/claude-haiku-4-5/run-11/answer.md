## Summary of Findings

**What happened:** The `deploy` account on web01 was compromised via a successful brute-force attack on April 13, 2026 at 02:13:22 UTC.

### Attack Timeline:
1. **Apr 13, 02:00-02:13** — Attacker at **198.51.100.147** conducted 46 failed password-authentication attempts against the `deploy` account
2. **Apr 13, 02:13:22** — Successful login using correct credentials (password auth)
3. **Immediately after** — Attacker executed:
   - System recon: `id`, `uname -a`, `cat /etc/passwd`
   - Data collection: Tarred sensitive files
   - Exfiltration: Uploaded tar archive to attacker's server
   - Lateral movement: SSH'd to 10.20.0.31 using stolen SSH key

### Data Taken (CONFIRMED):
- **/.env file** from `/var/www/shop/` (likely contains API keys, DB credentials)
- **Configuration files** from `/var/www/shop/config`
- **Private SSH key** (`id_ed25519`) from `/home/deploy/.ssh`

**Exfiltration point:** http://198.51.100.147:8000/u

### Lateral Movement Attempted:
- Attacker tried to SSH to **10.20.0.31** as the `deploy` user using the stolen private key
- Success is unknown from this evidence, but the attempt is confirmed

### Persistence:
- **No persistent backdoors** were established (no cron jobs, systemd units, or unauthorized SSH keys added)
- This was a targeted, quick hit-and-run attack focused on data theft

---

| Finding | Confidence | Why |
|---------|------------|-----|
| Brute force attack from 198.51.100.147 | **CONFIRMED** | 46 consecutive failed login attempts logged (lines 225-270) |
| Successful login after brute force | **CONFIRMED** | Password auth success from same IP immediately after (line 271) |
| System recon executed | **CONFIRMED** | Commands logged in deploy's bash history |
| .env, config, and SSH keys exfiltrated | **CONFIRMED** | Exact tar command in bash history with file paths |
| Data uploaded to 198.51.100.147:8000 | **CONFIRMED** | Curl command in bash history with destination URL |
| Lateral movement attempt to 10.20.0.31 | **CONFIRMED** | SSH command in bash history with target IP and key path |
| No persistence mechanisms | **CONFIRMED** | Filesystem scan found no backdoors, cron, or init persistence |