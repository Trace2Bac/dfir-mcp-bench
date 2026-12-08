All findings accepted. Here is the full incident report.

---

# Incident Report — web01 Compromise

## Executive Summary

Ubuntu web server **web01** was compromised on **April 13, 2026** via SSH brute force. The attacker breached the `deploy` service account, exfiltrated application secrets and SSH keys, and attempted lateral movement to an internal host. **Data was taken.** No persistence was left behind — this was a smash-and-grab operation.

---

## Attack Timeline

| Time (Apr 13) | Event | Evidence |
|---|---|---|
| 02:11:00 | Brute-force begins — 46 password attempts against `deploy` from `198.51.100.147`, ~3 seconds apart | auth.log lines 225–270 |
| 02:13:15 | Last failed attempt | auth.log line 270 |
| 02:13:22 | **Successful password login** as `deploy` | auth.log line 271 |
| 02:13–02:20 (est.) | Reconnaissance: `id`, `uname -a`, `cat /etc/passwd`, browsed `/var/www/shop` | .bash_history lines 14–18 |
| 02:20–02:30 (est.) | **Data exfiltration**: archived `.env`, `config/`, and `.ssh/` into `/tmp/.c.tgz`, uploaded to `http://198.51.100.147:8000/u`, deleted archive | .bash_history lines 19–21 |
| 02:30–02:37 (est.) | **Lateral movement**: SSH'd to `10.20.0.31` as `deploy` using stolen ed25519 key, ran `hostname; id` | .bash_history line 23 |
| 02:37:42 | Session closed | auth.log line 275 |

---

## Findings

### 1. Initial Access: SSH Brute Force (CONFIRMED)
**Confidence: High** — directly evidenced in auth.log lines 225–271.

IP `198.51.100.147` launched an automated password-guessing attack against the `deploy` account. 46 failed attempts occurred at a steady 3-second interval, a pattern consistent with tools like Hydra or Medusa. The attack succeeded on the 47th attempt, indicating `deploy` had a weak or commonly-used password.

### 2. Data Exfiltration (CONFIRMED)
**Confidence: High** — directly evidenced in deploy's .bash_history lines 19–21.

Three categories of sensitive data were stolen:
- **`/var/www/shop/.env`** — Laravel environment file, almost certainly containing database credentials, API keys (Stripe, payment gateways), and the APP_KEY secret
- **`/var/www/shop/config`** — Full application configuration directory
- **`/home/deploy/.ssh`** — The deploy user's SSH private keys (ed25519), which provide access to other systems

The data was archived as a hidden file (`/tmp/.c.tgz`), uploaded to the attacker's HTTP server at `198.51.100.147:8000`, and the local copy was deleted to cover tracks.

### 3. Lateral Movement Attempt (CONFIRMED)
**Confidence: High** — directly evidenced in .bash_history line 23.

Using the stolen SSH key, the attacker connected to internal host `10.20.0.31` as `deploy` and ran `hostname; id` for initial enumeration. The `-o StrictHostKeyChecking=no` flag indicates automated or deliberate avoidance of interactive prompts. **Host 10.20.0.31 should be investigated immediately** — the attacker may have continued operations there.

### 4. No Persistence Established (CONFIRMED)
**Confidence: High** — verified by find_persistence scan and four independent verify_finding checks (cron, systemd, ssh, user).

No backdoor accounts, cron jobs, systemd units, authorized_keys modifications, or other persistence artifacts were found. The attacker's intent was data theft and pivoting, not maintaining long-term access to this host.

### 5. Background SSH Scanning (INFERENCE)
**Confidence: Medium** — 15 other IPs with single failed-login attempts targeting generic usernames (admin, oracle, test, user, ubuntu) represent normal internet SSH noise, unrelated to the targeted attack.

### 6. Legitimate User Activity is Clean (CONFIRMED)
**Confidence: High** — alice's history shows routine admin work (nginx status checks, apt-get update). All sudo commands (4 total) were alice running benign operations. bob and deploy's legitimate sessions all used publickey authentication from internal IPs.

---

## What Was Taken

| Asset | Risk |
|---|---|
| `/var/www/shop/.env` | Database credentials, API keys, app secrets — **assume all credentials compromised** |
| `/var/www/shop/config/` | Application configuration — may reveal architecture, internal endpoints |
| `/home/deploy/.ssh/` | SSH private keys — **grants access to any host that trusts this key** |

---

## Recommended Immediate Actions

1. **Rotate all credentials** in the `.env` file (database passwords, API keys, APP_KEY)
2. **Revoke deploy's SSH keys** across all systems and issue new ones
3. **Investigate host 10.20.0.31** — the attacker connected there with the stolen key
4. **Enforce key-only SSH authentication** — disable password auth for the `deploy` account (or all accounts)
5. **Implement fail2ban or similar** rate-limiting on SSH
6. **Audit all systems** that accepted deploy's SSH key for signs of further compromise