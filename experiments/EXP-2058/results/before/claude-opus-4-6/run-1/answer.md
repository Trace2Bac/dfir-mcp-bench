All 8 claims accepted. Here's the full incident report:

---

# Incident Report — web01 Compromise

## Executive Summary

An external attacker at **198.51.100.147** brute-forced the `deploy` account's SSH password, gained access, and **exfiltrated sensitive application data and SSH keys** from the host. They also attempted lateral movement to an internal server. No persistent backdoor was installed.

## Attack Timeline (Apr 13, 2026)

| Time (UTC) | Event |
|---|---|
| 02:11:00 | Brute-force begins — 46 password attempts at 3-second intervals against `deploy` |
| 02:13:15 | Last failed attempt |
| 02:13:22 | **Successful password login** as `deploy` from 198.51.100.147 |
| ~02:14–02:20 | Host recon: `id`, `uname -a`, `cat /etc/passwd`, app directory listing, read `.env`, read `known_hosts` |
| ~02:20–02:30 | **Data exfiltration**: archived `/var/www/shop/.env`, `/var/www/shop/config/`, `/home/deploy/.ssh/` → uploaded to `http://198.51.100.147:8000/u` → deleted archive |
| ~02:30–02:35 | **Lateral movement attempt**: SSH to `10.20.0.31` as `deploy` using stolen ed25519 key |
| 02:37:42 | Session closed |

## Findings

### CONFIRMED (high confidence — independently verified)

1. **SSH Brute Force** — 46 failed password attempts from 198.51.100.147 targeting `deploy` (auth.log lines 225–270). The 3-second interval and unique source ports per attempt indicate automated tooling.

2. **Successful Compromise** — Password authentication succeeded at 02:13:22 (auth.log line 271), 7 seconds after the last failure. This confirms the `deploy` password was weak enough to fall within the attacker's wordlist.

3. **Data Exfiltrated** — The attacker stole three categories of sensitive data:
   - **`/var/www/shop/.env`** — Laravel environment file, likely containing database credentials, API keys, app encryption key
   - **`/var/www/shop/config/`** — Application configuration directory
   - **`/home/deploy/.ssh/`** — The deploy user's SSH keys (ed25519 private key), enabling impersonation on any host that trusts this key

4. **Reconnaissance** — System enumeration commands mapped users, OS version, web app layout, and SSH trust relationships before the main objective.

5. **Anti-Forensics** — The exfiltration archive (`/tmp/.c.tgz`) was deleted after upload. The commands remain visible in `.bash_history` because the attacker did not clear it.

6. **Background Scanning** — 15 other IPs made single-attempt probes against common usernames; these are internet noise, not related to the targeted attack.

### INFERENCE (moderate confidence — evidence supports but can't fully confirm)

7. **Lateral Movement Attempt** — The attacker SSHed to `10.20.0.31` with the deploy key and ran `hostname; id`. Whether this succeeded cannot be determined from web01's evidence alone — **10.20.0.31 must be investigated separately**.

8. **No Persistence Installed** — No cron jobs, systemd units, authorized_keys changes, backdoor accounts, shell init modifications, or rootkit indicators were found. The attacker appeared focused on smash-and-grab data theft rather than maintaining long-term access.

## Immediate Recommendations

1. **Rotate all secrets** in `/var/www/shop/.env` (database passwords, API keys, APP_KEY)
2. **Revoke and regenerate** deploy's SSH keypair on all hosts that trusted it
3. **Force password reset** for the `deploy` account; switch to key-only auth
4. **Investigate 10.20.0.31** for signs of compromise via the stolen deploy key
5. **Disable password authentication** in sshd_config server-wide; require publickey only
6. **Deploy fail2ban** or rate-limiting to block brute-force attempts
7. **Audit** all hosts listed in deploy's `known_hosts` — those are reachable targets using the stolen key