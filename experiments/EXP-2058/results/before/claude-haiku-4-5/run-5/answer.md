## Forensic Analysis Summary: web01 Compromise

**What Happened:**
IP address `198.51.100.147` **successfully compromised the server via brute force** on April 13 at 02:13:22. The attacker brute-forced the `deploy` user account (46 failed password attempts) and then gained access using a compromised password.

**Data Exfiltration - YES, CONFIRMED:**
The attacker immediately exfiltrated critical data:
- **`/var/www/shop/.env`** — environment secrets and credentials
- **`/var/www/shop/config`** — application configuration  
- **`/home/deploy/.ssh`** — SSH private keys (enabling future access or lateral movement)

The attacker compressed these into a tar archive and uploaded them to their C2 server at `198.51.100.147:8000` over HTTP.

---

## Findings & Confidence Levels

| Finding | Confidence | Why |
|---------|-----------|-----|
| **Brute force attack from 198.51.100.147** | **CONFIRMED** | 46 failed login attempts from that IP in auth.log (lines 225-270), independently verified by tool re-check |
| **Successful compromise after brute force** | **CONFIRMED** | Password login success from same IP as deploy user (line 271, Apr 13 02:13:22), verified against auth.log |
| **Data exfiltration occurred** | **CONFIRMED** | Bash history shows attacker archived .env, config, and .ssh files, then curled them to attacker's HTTP server on port 8000 |
| **Lateral movement reconnaissance** | **CONFIRMED** | Bash history shows `ssh -o StrictHostKeyChecking=no` command to 10.20.0.31, plus system recon (id, uname, /etc/passwd reads) |
| **No on-disk persistence found** | **CONFIRMED** | Filesystem scan found no rootkits, cron backdoors, systemd units, or authorized_keys modifications; attacker relied on exfiltrated SSH keys instead |

**Threat Level:** 🔴 **CRITICAL** — Credentials and SSH keys compromised; attacker can access the system and potentially pivot to other internal hosts (10.20.0.31 was targeted).