All 8 claims accepted. Here is the final incident report.

---

# Incident Report — web01 Compromise

## Executive Summary

On **April 13, 2026 at 02:11 UTC**, the Ubuntu web server `web01` was compromised via SSH brute-force. The attacker gained access to the `deploy` service account, exfiltrated sensitive application secrets and SSH keys, and attempted lateral movement to an internal host. The entire attack lasted approximately 24 minutes. No persistence mechanisms were installed.

## Attack Timeline

| Time (Apr 13) | Event | Evidence |
|---|---|---|
| 02:11:00 | Brute-force begins — 46 password attempts against `deploy` from `198.51.100.147` at 3-second intervals | auth.log:225–270 |
| 02:13:22 | Password guessed — attacker logs in as `deploy` | auth.log:271 |
| ~02:14–02:20 | Reconnaissance — `id`, `uname -a`, `cat /etc/passwd`, enumeration of `/var/www/shop` | .bash_history:14–18 |
| ~02:20–02:30 | **Data exfiltration** — attacker tars up `.env`, `config/`, and `.ssh/` into `/tmp/.c.tgz`, then uploads via `curl` to `http://198.51.100.147:8000/u` | .bash_history:19–20 |
| ~02:30–02:35 | Anti-forensics — `rm -f /tmp/.c.tgz` deletes the staging archive | .bash_history:21 |
| ~02:35–02:37 | Lateral movement attempt — SSH to `10.20.0.31` as `deploy` using stolen ed25519 key | .bash_history:23 |
| 02:37:42 | Session ends | auth.log:275 |

## Findings

### 1. Initial Access: SSH Brute-Force (CONFIRMED — independently verified)
- **Attacker IP:** `198.51.100.147`
- **Target account:** `deploy` (uid 1002)
- **Method:** 46 automated password guesses at exactly 3-second intervals, then success on attempt 47
- **Root cause:** Password authentication was enabled for the `deploy` service account. All other legitimate logins to this server use public-key authentication.
- **Confidence: HIGH** — verified against raw auth.log by two independent checks.

### 2. Data Exfiltration (CONFIRMED — cited from bash_history)
The attacker stole three categories of sensitive data:
- **`/var/www/shop/.env`** — Laravel environment file, likely containing database credentials, API keys, app secrets
- **`/var/www/shop/config/`** — Application configuration directory
- **`/home/deploy/.ssh/`** — SSH keys for the deploy account (including `id_ed25519`)

These were bundled into a hidden archive (`/tmp/.c.tgz`) and uploaded to the attacker's server at `http://198.51.100.147:8000/u` via `curl -s -T`. The archive was then deleted.

- **Confidence: HIGH** — the commands are recorded verbatim in deploy's `.bash_history`, and they are contextually consistent with the authenticated session window (02:13–02:37).

### 3. Lateral Movement Attempt (CONFIRMED — cited from bash_history)
The attacker used the stolen SSH key to SSH into internal host `10.20.0.31` as `deploy`, executing `hostname; id` for initial reconnaissance. Whether this succeeded **cannot be determined** from web01's logs alone — the target host (10.20.0.31) must be examined.

- **Confidence: HIGH** that the attempt was made. **UNCERTAIN** whether it succeeded.

### 4. No Persistence Installed (CONFIRMED — verified by multiple checks)
Scans of cron, systemd units, SSH authorized_keys, /etc/passwd, and shell init files found no attacker-installed persistence. No new user accounts were created. The attacker's approach was smash-and-grab: exfiltrate secrets and move laterally, not maintain long-term access.

- **Confidence: HIGH** — corroborated by persistence scanner, user-event analysis, and four independent verify_finding checks.

### 5. Background Noise
15 other external IPs each made 1 failed login attempt against common usernames (admin, oracle, test, ubuntu, user) throughout the log period — typical internet scanning noise, not part of this incident.

## Indicators of Compromise

| IOC | Type | Context |
|---|---|---|
| `198.51.100.147` | IPv4 | Attacker IP — brute-force source and exfil destination |
| `http://198.51.100.147:8000/u` | URL | Exfiltration endpoint |
| `10.20.0.31` | IPv4 (internal) | Lateral movement target |
| `/tmp/.c.tgz` | File path | Staging archive (deleted by attacker) |

## Immediate Recommendations

1. **Rotate all secrets** in `/var/www/shop/.env` — database passwords, API keys, app key
2. **Revoke and regenerate** deploy's SSH keys on all hosts that trust them
3. **Investigate 10.20.0.31** for compromise — the attacker had the deploy user's SSH key and attempted to log in
4. **Disable password authentication** for SSH (`PasswordAuthentication no` in sshd_config) — all legitimate users already use key-based auth
5. **Implement fail2ban** or equivalent rate-limiting to block brute-force attacks
6. **Audit the `deploy` account** — a service account should not have an interactive shell or password-based SSH access