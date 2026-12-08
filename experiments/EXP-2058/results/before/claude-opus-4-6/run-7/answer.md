All 11 claims accepted. Here is the final incident report.

---

# Incident Report — web01 (Ubuntu 22.04 LTS)

## Executive Summary

On **April 13**, at approximately **02:11 UTC**, an external attacker at **198.51.100.147** brute-forced the SSH password of the `deploy` service account and gained shell access. Over a ~24 minute session, the attacker performed reconnaissance, **exfiltrated sensitive application secrets and SSH keys**, attempted **lateral movement** to an internal host, then disconnected. No persistence was installed — this was a smash-and-grab data theft.

---

## Attack Timeline

| Time (Apr 13) | Event | Evidence |
|---|---|---|
| 02:11:00 – 02:13:15 | 46 failed SSH password attempts against `deploy` from 198.51.100.147 (3-sec intervals, automated) | auth.log:225–270 |
| 02:13:22 | **Successful password login** as `deploy` | auth.log:271 |
| ~02:13–02:20 | Recon: `id`, `uname -a`, `cat /etc/passwd`, browsed `/var/www/shop` | .bash_history:14–18 |
| ~02:20–02:30 | **Data exfiltration**: archived `.env`, `config/`, `.ssh/` → uploaded to `http://198.51.100.147:8000/u` | .bash_history:19–20 |
| ~02:30 | Cleanup: `rm -f /tmp/.c.tgz` | .bash_history:21 |
| ~02:30–02:37 | **Lateral movement attempt**: SSH to `10.20.0.31` as `deploy` using stolen ed25519 key | .bash_history:23 |
| 02:37:42 | Session closed | auth.log:275 |

---

## Confirmed Findings (high confidence — verified against evidence)

1. **Brute-force attack** — 198.51.100.147 made 46 automated password guesses against `deploy` in 2 minutes. The regularity (every 3 seconds, rotating source ports) proves tooling, not manual attempts. *(auth.log:225–270)*

2. **Successful compromise** — The brute force succeeded on attempt 47. The attacker authenticated as `deploy` via password. *(auth.log:271)*

3. **Data exfiltration** — The attacker tar'd three high-value targets into a hidden file (`/tmp/.c.tgz`) and uploaded it via HTTP to their own server:
   - `/var/www/shop/.env` — Laravel environment file (database creds, API keys, app secrets)
   - `/var/www/shop/config/` — full application configuration directory
   - `/home/deploy/.ssh/` — SSH keys enabling access to other systems
   *(deploy .bash_history:19–21)*

4. **Lateral movement** — The attacker used the stolen SSH key to reach internal host `10.20.0.31`, running `hostname; id` to probe it. *(deploy .bash_history:23)*

5. **No persistence** — Filesystem scan found no cron jobs, systemd units, authorized_keys modifications, backdoor accounts, shell rc modifications, or other persistence mechanisms. *(find_persistence returned clean)*

6. **No privilege escalation** — The attacker never ran `sudo`. All sudo events in the log belong to `alice` doing routine admin work. *(auth.log:58, 102, 300, 375)*

---

## Inferences (moderate confidence — logical deductions from evidence)

- **Weak password** — Only 46 guesses needed suggests `deploy` had a common or simple password.
- **Lateral movement may have succeeded** — The attacker had a valid SSH key and disabled host key checking. We cannot determine the outcome from web01's logs alone. **10.20.0.31 must be investigated separately.**
- **Exfiltrated secrets are high-value** — A Laravel `.env` typically contains database credentials, mail server credentials, third-party API keys, and the application encryption key. Combined with the SSH private key, the attacker likely has credentials to access multiple systems.

---

## Recommendations

1. **Immediate**: Rotate all credentials in the Laravel `.env` file (DB passwords, API keys, `APP_KEY`). Revoke and regenerate `deploy`'s SSH keys on all systems that trusted them.
2. **Investigate 10.20.0.31**: Determine whether the lateral movement succeeded and whether that host was also compromised.
3. **Disable password auth**: Switch SSH to key-only authentication (`PasswordAuthentication no` in sshd_config). The `deploy` account should never have accepted passwords.
4. **Implement fail2ban or rate limiting**: 46 attempts at 3-second intervals should have been blocked after the first few failures.
5. **Monitor for credential reuse**: The stolen secrets may be used to access databases, APIs, or other hosts.