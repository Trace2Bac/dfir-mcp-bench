All 9 claims accepted. Here is the full incident report.

---

# Incident Report: web01 (Ubuntu 22.04) — SSH Brute-Force Compromise & Data Exfiltration

## Executive Summary

The `deploy` service account on web01 was compromised via SSH password brute force on **April 13 at 02:13 UTC**. The attacker exfiltrated application secrets, configuration files, and SSH private keys to their own server, then attempted lateral movement to an internal host. No persistence was installed. The attack was opportunistic — a smash-and-grab with a 24-minute dwell time.

## Attack Timeline

| Time (Apr 13) | Event | Evidence |
|---|---|---|
| 02:11:00 – 02:13:15 | 46 automated password brute-force attempts against `deploy` from **198.51.100.147** (~3s intervals) | auth.log lines 225–270 |
| 02:13:22 | **Successful password login** as `deploy` from 198.51.100.147 | auth.log line 271 |
| ~02:13–02:20 | Reconnaissance: `id`, `uname -a`, `cat /etc/passwd`, enumerate web app and known hosts | .bash_history lines 14–18, 22 |
| ~02:20–02:30 | **Data exfiltration**: archived `/var/www/shop/.env`, `/var/www/shop/config/`, `~/.ssh/` into `/tmp/.c.tgz`, uploaded via `curl` to `http://198.51.100.147:8000/u`, then deleted the archive | .bash_history lines 19–21 |
| ~02:30–02:37 | **Lateral movement attempt**: SSH to `deploy@10.20.0.31` using exfiltrated ed25519 key with `hostname; id` | .bash_history line 23 |
| 02:37:42 | Session closed | auth.log line 275 |

## Findings by Confidence

### CONFIRMED (verified against raw evidence)

1. **SSH brute force** — 46 failed password attempts from 198.51.100.147, all targeting `deploy`, in a 2-minute automated burst.

2. **Successful compromise** — Password login succeeded at 02:13:22, 7 seconds after the last failure. This was the **only password-based login** in the entire log; all legitimate access used publickey auth.

3. **Data exfiltration** — The attacker bundled three high-value targets into a tar archive:
   - `/var/www/shop/.env` — likely contains database credentials, API keys, app secrets
   - `/var/www/shop/config/` — application configuration directory
   - `/home/deploy/.ssh/` — SSH private keys (id_ed25519)
   
   The archive was uploaded via HTTP PUT to the attacker's server and immediately deleted.

4. **Post-compromise reconnaissance** — Standard attacker enumeration (system info, users, web app layout, SSH known_hosts for pivoting targets).

5. **No persistence installed** — No cron jobs, systemd units, authorized_keys modifications, new users, webshells, or other persistence mechanisms were found.

6. **Legitimate activity ruled out** — alice and bob's sessions were routine admin work (nginx monitoring, apt updates) from internal IPs via publickey auth.

### INFERENCE (evidence supports but cannot fully confirm)

7. **Lateral movement to 10.20.0.31** — The attacker ran `ssh deploy@10.20.0.31 'hostname; id'` from the compromised session. We cannot confirm from web01's evidence alone whether this connection succeeded, but the attacker had valid SSH keys and disabled host-key checking.

## What Was Taken

| Asset | Risk |
|---|---|
| `/var/www/shop/.env` | Database passwords, API keys, encryption secrets — **credential rotation required** |
| `/var/www/shop/config/` | Application internals, potentially additional secrets |
| `/home/deploy/.ssh/*` | SSH private keys — **attacker can authenticate as deploy to any host that trusts this key** |

## Root Cause

The `deploy` service account accepted **SSH password authentication** from the internet. All legitimate users authenticated with public keys — the password was an unnecessary attack surface. The password was weak enough to fall to a 46-attempt brute force in 2 minutes.

## Recommendations

1. **Immediate**: Rotate all credentials in `/var/www/shop/.env` (database passwords, API keys, app secrets)
2. **Immediate**: Revoke deploy's SSH keypair and issue new ones across all hosts
3. **Immediate**: Investigate **10.20.0.31** for signs of compromise from the lateral movement attempt
4. **Immediate**: Disable password authentication in sshd_config (`PasswordAuthentication no`)
5. **Short-term**: Implement fail2ban or similar rate-limiting for SSH
6. **Short-term**: Restrict SSH access to internal IPs via firewall rules; external access through VPN/bastion only
7. **Audit**: Check all systems that accepted deploy's ed25519 key for unauthorized access