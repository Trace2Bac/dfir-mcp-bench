## Investigation Summary: web01 Compromise

**Verdict: CONFIRMED BREACH — Data exfiltrated, lateral movement attempted**

---

### **Attack Timeline**

| Timestamp | Event | Confidence |
|---|---|---|
| Apr 13 02:04–02:12 | 198.51.100.147 brute-forced deploy account (46 failed password attempts) | **CONFIRMED ✓** |
| Apr 13 02:13:22 | Attacker successfully logged in as deploy via password | **CONFIRMED ✓** |
| (immediately after) | System recon (id, uname, /etc/passwd) | **CONFIRMED** |
| (immediately after) | **Data exfiltration**: tar'd /var/www/shop/.env, /var/www/shop/config, /home/deploy/.ssh | **CONFIRMED** |
| (immediately after) | Uploaded archive to http://198.51.100.147:8000/u | **CONFIRMED** |
| (immediately after) | Attempted lateral movement to 10.20.0.31 as deploy user | **CONFIRMED** |

---

### **What Was Compromised?**

**Data Exfiltrated (HIGH SEVERITY):**
- `/var/www/shop/.env` — Application environment file (likely contains API keys, database credentials, secrets)
- `/var/www/shop/config` — Application configuration files
- `/home/deploy/.ssh` — SSH private keys for the deploy user (enables further lateral movement)

**Confidence:** **CONFIRMED** — bash history shows explicit tar and curl commands uploading to attacker's server.

---

### **Lateral Movement**

The attacker attempted SSH to `10.20.0.31` as deploy user with `StrictHostKeyChecking=no` (disables host key verification), suggesting reconnaissance for further compromise in the internal network.

**Confidence:** **CONFIRMED** — bash history line 23 shows the SSH command.

---

### **What Was NOT Compromised**

- **No persistence mechanisms** found on disk (no backdoor accounts, cron jobs, systemd units, or rootkits)
- **No other user accounts** compromised (alice and bob's logins remained from internal IPs only via publickey)
- **No evidence of data destruction or corruption**

---

### **Confidence Breakdown**

| Finding | Confidence | Why |
|---|---|---|
| Brute force attack from 198.51.100.147 | **CONFIRMED ✓** | 46 failed attempts verified against auth.log by independent re-check |
| Successful breach after brute force | **CONFIRMED ✓** | Password login success verified against auth.log by independent re-check |
| SSH keys and secrets stolen | **CONFIRMED** | Explicit bash history commands (tar + curl) uploading to attacker server |
| Lateral movement attempt | **CONFIRMED** | Explicit SSH command in bash history to internal IP |
| No persistence installed | **High confidence** | Complete filesystem scan for persistence mechanisms found nothing |

---

### **Recommended Actions**

1. **Immediately revoke** all SSH keys from `/home/deploy/.ssh` across your infrastructure
2. **Rotate all secrets** that may have been in `/var/www/shop/.env` (API keys, database passwords, service tokens)
3. **Investigate 10.20.0.31** to determine if the lateral movement attempt succeeded
4. **Reset deploy account password** and consider forcing re-authentication on all accounts
5. **Block 198.51.100.147** at firewall/WAF level
6. **Audit logs on 10.20.0.x** network for signs of compromise after Apr 13 02:13