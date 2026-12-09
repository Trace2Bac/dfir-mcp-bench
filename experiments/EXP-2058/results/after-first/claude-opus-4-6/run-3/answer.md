Report accepted. Here is the full incident analysis.

---

# Incident Report — web01 (Ubuntu 22.04 LTS)

## Executive Summary

The `deploy` service account on web01 was compromised via SSH password brute-force from **198.51.100.147** on **April 13 at 02:13 UTC**. During a 24-minute session, the attacker performed reconnaissance, **exfiltrated application secrets and SSH private keys**, attempted lateral movement to an internal host, and cleaned up staging artifacts. No persistent backdoor was installed.

## Attack Timeline

| Time (Apr 13) | Event | Evidence |
|---|---|---|
| 02:11:00 – 02:13:15 | 46 failed SSH password attempts against `deploy` from 198.51.100.147 (3-sec intervals, automated) | auth.log lines 225–270 |
| 02:13:22 | Successful SSH login as `deploy` via password | auth.log line 271 |
| ~02:13–02:15 | Recon: `id`, `uname -a`, `cat /etc/passwd` | .bash_history lines 14–16 |
| ~02:15–02:20 | Browsed web app, read `/var/www/shop/.env` (database creds, API keys) | .bash_history lines 17–18 |
| ~02:20–02:25 | Exfiltration: tarred `.env`, `config/`, and `~/.ssh/` → uploaded to `http://198.51.100.147:8000/u` | .bash_history lines 19–20 |
| ~02:25 | Anti-forensic cleanup: `rm -f /tmp/.c.tgz` | .bash_history line 21 |
| ~02:25–02:35 | Lateral movement attempt: SSH'd to `10.20.0.31` as `deploy` using stolen ed25519 key | .bash_history lines 22–23 |
| 02:37:42 | Session closed | auth.log line 275 |

## Findings by Confidence

### CONFIRMED (verified against evidence)

1. **Brute-force attack** — 198.51.100.147 made 46 failed SSH password attempts against `deploy` in ~2 minutes. The machine-gun 3-second interval indicates an automated tool. *(auth.log lines 225–270)*

2. **Successful compromise** — The same IP authenticated as `deploy` via password 7 seconds after the last failure. *(auth.log line 271)*

3. **Data exfiltration** — The attacker bundled three high-value targets into a hidden tarball (`/tmp/.c.tgz`) and exfiltrated them via HTTP:
   - `/var/www/shop/.env` — likely contains database credentials, API keys, and app secrets
   - `/var/www/shop/config/` — Laravel application configuration directory
   - `/home/deploy/.ssh/` — SSH private keys (ed25519), enabling access to any host that trusts this key
   *(bash_history lines 19–20)*

4. **Lateral movement attempt** — Attacker used deploy's SSH key to connect to internal host `10.20.0.31`, running `hostname; id` for recon. *(bash_history line 23)*

5. **Host reconnaissance** — Standard post-exploitation enumeration of the compromised host. *(bash_history lines 14–16)*

6. **Anti-forensic cleanup** — Deleted the staging tarball to hide the exfil artifact. (They did not clear bash_history, which preserved the full command trail.) *(bash_history line 21)*

7. **No attacker sudo escalation** — The attacker never ran sudo. All sudo commands in auth.log belong to `alice` doing routine admin work. *(auth.log verified)*

### INFERENCE (supported but not independently verified)

8. **Weak password** — 46 attempts is very few for a brute-force; this suggests `deploy` had a dictionary password or a common/short password.

9. **No persistent backdoor** — The persistence scan found no cron jobs, systemd units, authorized_keys entries, shell init modifications, ld.so.preload changes, or new users attributable to the attacker. Future access would depend on the compromised password or the exfiltrated SSH keys.

10. **Clear attacker/legitimate boundary** — bash_history lines 1–13 are normal deploy operations (git pull, composer install, artisan migrate); lines 14–24 are attacker activity. The boundary aligns with the brute-force login timestamp.

### UNCERTAIN

11. **Lateral movement success** — The SSH to `10.20.0.31` was attempted, but without logs from that host, it's unknown whether it succeeded. If `deploy`'s key was authorized there, it likely did.

## What Was Taken

| Data | Risk |
|---|---|
| `/var/www/shop/.env` | Database credentials, API keys, encryption keys — full application compromise |
| `/var/www/shop/config/` | App configuration — may contain additional secrets and service endpoints |
| `/home/deploy/.ssh/` (private keys) | SSH access to any host trusting deploy's ed25519 key — lateral movement enabler |

## Background Noise

15 other external IPs each made exactly 1 failed login attempt against common usernames (oracle, admin, test, user, ubuntu) over the log period — routine internet scanning, unrelated to the compromise. All legitimate logins by alice, bob, and deploy used public-key auth from internal 10.20.0.x addresses.

## Recommended Actions

1. **Immediately** rotate the `deploy` password and disable password auth for that account
2. **Revoke and rekey** deploy's SSH ed25519 keypair on all hosts
3. **Rotate all secrets** in `/var/www/shop/.env` (database passwords, API keys, APP_KEY)
4. **Investigate 10.20.0.31** — examine its auth logs for successful SSH from deploy's key after 02:25 Apr 13
5. **Enable fail2ban or similar** to block brute-force attempts
6. **Disable SSH password authentication** server-wide (all legitimate users already use public-key auth)