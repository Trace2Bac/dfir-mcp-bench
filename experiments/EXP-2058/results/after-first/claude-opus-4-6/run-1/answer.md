All 8 claims accepted. Here is the final report.

---

# Incident Report — web01 (Ubuntu 22.04 LTS)

## Executive Summary

The `deploy` service account on web01 was compromised via an automated SSH password brute force attack from **198.51.100.147** on **April 13 at 02:13 UTC**. During a 24-minute session, the attacker performed reconnaissance, **exfiltrated sensitive application secrets and SSH private keys**, attempted lateral movement to an internal host, and then disconnected. No persistence was established and no privilege escalation occurred. This was a smash-and-grab intrusion.

## Attack Timeline

| Time (Apr 13) | Event | Evidence |
|---|---|---|
| 02:11:00 – 02:13:15 | Automated brute force: 46 failed password attempts against `deploy` at 3-second intervals | auth.log:225–270 |
| 02:13:22 | **Successful password login** as `deploy` from 198.51.100.147 | auth.log:271 |
| ~02:13–02:15 | Recon: `id`, `uname -a`, `cat /etc/passwd` | .bash_history:14–16 |
| ~02:15–02:20 | Targeted data discovery: browsed `/var/www/shop`, read `.env` file | .bash_history:17–18 |
| ~02:20–02:25 | **Data exfiltration**: archived `.env`, `config/`, and `.ssh/` → uploaded to `http://198.51.100.147:8000/u` → deleted archive | .bash_history:19–21 |
| ~02:25–02:35 | Read `known_hosts`, then SSH'd to **10.20.0.31** as deploy (lateral movement probe) | .bash_history:22–23 |
| 02:37:42 | Session closed | auth.log:275 |

## Findings

### 1. Initial Access — SSH Brute Force (CONFIRMED, independently verified)
198.51.100.147 launched an automated password-guessing attack exclusively targeting the `deploy` account. 46 failed attempts occurred at precise 3-second intervals, followed by a successful login 7 seconds later. All legitimate users (alice, bob, deploy) normally log in via public key from internal 10.20.0.x addresses — this external password login at 2 AM is anomalous.

### 2. Data Exfiltration (CONFIRMED, evidence-cited)
The attacker stole three categories of sensitive data:
- **`/var/www/shop/.env`** — Laravel environment file, likely containing database credentials, API keys, and application secrets
- **`/var/www/shop/config/`** — Full application configuration directory
- **`/home/deploy/.ssh/`** — SSH private keys for the deploy account (enabling potential access to any server that trusts this key)

The data was bundled into a hidden tarball (`/tmp/.c.tgz`), uploaded via `curl -T` to the attacker's HTTP server at `198.51.100.147:8000`, and the local copy was deleted.

**Confidence: HIGH** — The commands are unambiguous in bash_history lines 19–21. The curl upload to the same IP that conducted the brute force confirms exfiltration to the attacker.

### 3. Lateral Movement Attempt (INFERENCE)
The attacker used the deploy user's ed25519 key to SSH to internal host **10.20.0.31** with `StrictHostKeyChecking=no` (indicating a first-time connection). The probe command was `hostname; id` — basic recon.

**Confidence: MEDIUM** — The command is in bash_history (line 23), but whether it succeeded cannot be determined from web01's logs. Host 10.20.0.31 must be examined separately.

### 4. No Persistence (CONFIRMED)
No persistence mechanisms were found: no backdoor accounts, no SSH authorized_keys modifications, no cron jobs, no systemd units, no shell init changes, no ld.so.preload manipulation. The attacker did not attempt to maintain access through web01 itself — the stolen SSH keys serve as the persistence vector.

### 5. No Privilege Escalation (CONFIRMED)
The attacker operated entirely as the unprivileged `deploy` user. No sudo commands from deploy appear in the auth log. All 4 sudo events belong to alice and are routine.

### 6. Background Noise
15 other external IPs each made a single failed login attempt against common usernames (admin, oracle, test, ubuntu, user) throughout April 10–14 — standard internet scanning noise, unrelated to the targeted attack.

## Immediate Recommendations

1. **Rotate all secrets** in `/var/www/shop/.env` (database passwords, API keys, app key)
2. **Revoke and reissue** deploy's SSH keys; audit `authorized_keys` on all hosts that accepted them, especially **10.20.0.31**
3. **Disable password authentication** in sshd_config — all legitimate access already uses public key
4. **Investigate 10.20.0.31** for signs of compromise via the stolen deploy key
5. **Restrict SSH source IPs** via firewall to the internal 10.20.0.0/24 range
6. **Implement fail2ban** or similar rate limiting for SSH