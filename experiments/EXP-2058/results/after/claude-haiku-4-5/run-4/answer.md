## Investigation Complete

**Verdict: CONFIRMED COMPROMISE WITH DATA EXFILTRATION**

---

### **Initial Access (CONFIRMED)**
- **Attacker IP:** 198.51.100.147 (not in threat cache)
- **Attack Type:** SSH brute force password attack
- **Target Account:** deploy
- **Attack Timeline:** 46 failed password attempts (Apr 13 00:14-02:12), then successful login at 02:13:22
- **Confidence:** **CONFIRMED** — independently verified in auth.log

### **Post-Breach Activity**
After gaining access, the attacker executed reconnaissance and data theft commands:

1. **System Reconnaissance** — standard recon commands (`id`, `uname -a`, `/etc/passwd`)

2. **Data Exfiltration (CONFIRMED)** — The attacker archived and exfiltrated:
   - **Application credentials:** `/var/www/shop/.env` (likely API keys, database passwords)
   - **Application configuration:** `/var/www/shop/config` 
   - **SSH private keys:** `/home/deploy/.ssh` (included the ed25519 key)
   - **Archive:** Created `/tmp/.c.tgz` then uploaded to `http://198.51.100.147:8000/u`
   - **Confidence:** **HIGH** — explicit tar/curl commands in bash history; archive and upload command chain is unambiguous

3. **Lateral Movement Attempt (HIGH CONFIDENCE)** — Attacker used stolen SSH key to pivot:
   - Command: `ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 deploy@10.20.0.31`
   - Targeted internal host at 10.20.0.31
   - Disabled strict host key checking to avoid prompts
   - **Confidence:** **HIGH** — explicit command in bash history suggests attempt to compromise neighboring systems

---

### **Key Findings**

| Finding | Confidence | Evidence |
|---------|-----------|----------|
| Brute force attack from 198.51.100.147 | **CONFIRMED** | 46 failed attempts, auth.log lines 225-270 |
| Successful compromise of deploy account | **CONFIRMED** | Password login at line 271 (Apr 13 02:13:22) |
| Data exfiltrated from web application | **HIGH** | bash_history lines 19-20: tar + curl upload |
| SSH keys stolen | **HIGH** | bash_history line 19: /home/deploy/.ssh included in archive |
| Lateral movement attempted | **HIGH** | bash_history line 23: SSH to 10.20.0.31 |
| **No persistence mechanisms** | **CONFIRMED** | No cron, systemd, backdoor keys, shell init modifications found |

---

### **Data Compromised**
✅ **YES — Sensitive data was stolen:**
- Application environment file (.env) containing credentials/API keys
- Application configuration
- Deploy user's SSH private keys (enabling lateral movement to 10.20.0.31 and potentially other hosts)

---

### **Attacker Profile**
- **Objective:** Quick in-and-out data theft (no persistence installed)
- **Sophistication:** Low-to-medium (brute force password attack; standard tooling)
- **Follow-up Risk:** HIGH — Stolen SSH keys could be used for continued lateral movement and future access