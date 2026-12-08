All 7 claims accepted. Here is the final incident report.

---

# Incident Report — web01 Compromise

## Executive Summary

On **April 13, 2026**, the Ubuntu web server `web01` was compromised via an SSH brute-force attack against the `deploy` service account. The attacker exfiltrated application secrets, configuration files, and SSH private keys, then attempted lateral movement to an internal host. The incident window was approximately **24 minutes** (02:13–02:37 UTC).

---

## Timeline of Events

| Time (Apr 13) | Event |
|---|---|
| 02:11:00 | Brute-force begins: 46 password guesses against `deploy` at 3-second intervals from `198.51.100.147` |
| 02:13:15 | Last failed attempt |
| 02:13:22 | **Successful SSH password login** as `deploy` from `198.51.100.147` (auth.log line 271) |
| ~02:13–02:20 | **Reconnaissance**: `id`, `uname -a`, `cat /etc/passwd`, `ls -la /var/www/shop`, `cat /var/www/shop/.env` |
| ~02:20–02:30 | **Data exfiltration**: attacker archived `/var/www/shop/.env`, `/var/www/shop/config`, and `/home/deploy/.ssh` into `/tmp/.c.tgz`, uploaded it via `curl` to `http://198.51.100.147:8000/u`, then deleted the archive |
| ~02:30–02:37 | **Lateral movement attempt**: SSH to internal host `10.20.0.31` as `deploy` using stolen SSH key, running `hostname; id` |
| 02:37:42 | Session closed |

---

## Findings

### 1. Initial Access: SSH Brute-Force (CONFIRMED)
**Confidence: High** — Independently verified against auth.log.

IP `198.51.100.147` launched an automated password-guessing attack targeting only the `deploy` account. The 46 attempts at exactly 3-second intervals indicate tooling (e.g., Hydra, Medusa), not manual attempts. The attack succeeded on the 47th attempt, indicating `deploy` had a weak/guessable password.

### 2. Data Exfiltration (CONFIRMED)
**Confidence: High** — Directly evidenced in `deploy`'s bash history (lines 19–21).

Three categories of sensitive data were stolen:
- **`/var/www/shop/.env`** — Laravel environment file, almost certainly contains database credentials, API keys, and application secrets
- **`/var/www/shop/config`** — Application configuration directory
- **`/home/deploy/.ssh`** — SSH private keys (id_ed25519), enabling impersonation of `deploy` on any server that trusts this key

The attacker used a hidden filename (`/tmp/.c.tgz`) and deleted the archive after upload — basic anti-forensics.

### 3. Lateral Movement Attempt (INFERENCE)
**Confidence: Medium** — Command is recorded in bash history (line 23), but we cannot confirm from web01's logs whether the connection to `10.20.0.31` succeeded.

The attacker used the stolen SSH key to reach `deploy@10.20.0.31` with host-key verification disabled (`-o StrictHostKeyChecking=no`). The recon commands (`hostname; id`) suggest this was an initial probe. **Host 10.20.0.31 should be investigated immediately.**

### 4. No Privilege Escalation (INFERENCE)
**Confidence: High** — Auth.log shows zero sudo events for `deploy`. All 4 sudo commands belong to `alice` doing routine admin work (apt-get update, reading logs).

The attacker operated entirely within `deploy`'s unprivileged access. This was sufficient because `deploy` already had read access to the web application's secrets and SSH keys.

### 5. No Persistence Installed (INFERENCE)
**Confidence: Medium** — Filesystem persistence scan found nothing (no cron jobs, systemd units, authorized_keys changes, backdoor accounts, or shell init modifications). However, the filesystem image is incomplete (no `/etc/crontab`, no systemd directories present), so persistence mechanisms outside the captured paths cannot be ruled out.

### 6. Background Noise
Fifteen other IPs each made a single failed SSH login attempt against generic accounts (admin, oracle, test, ubuntu, user) throughout the log period. These are typical internet-facing SSH scan noise and unrelated to the targeted `deploy` brute-force.

---

## IOCs

| Type | Value | Context |
|---|---|---|
| IP | `198.51.100.147` | Attacker source IP — brute-force origin and exfiltration destination |
| URL | `http://198.51.100.147:8000/u` | Exfiltration endpoint (HTTP PUT/upload) |
| Internal IP | `10.20.0.31` | Lateral movement target |
| Account | `deploy` | Compromised account |
| File | `/tmp/.c.tgz` | Exfiltration staging archive (deleted by attacker) |

---

## Recommended Immediate Actions

1. **Rotate all credentials** in `/var/www/shop/.env` — database passwords, API keys, app secrets are compromised
2. **Revoke and reissue** `deploy`'s SSH keys on all hosts that trust them
3. **Investigate host `10.20.0.31`** for signs of compromise via the stolen SSH key
4. **Reset `deploy`'s password** and enforce key-only SSH authentication
5. **Implement fail2ban** or equivalent brute-force protection — 46 rapid failed attempts should have triggered a lockout
6. **Audit SSH configuration** — password authentication should be disabled for service accounts; consider disabling it server-wide
7. **Review `deploy` account privileges** — a deployment service account should not need a login shell or password-based SSH access