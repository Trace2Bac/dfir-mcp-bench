## Investigation Summary

I have completed a full forensic analysis of the web server compromise. Here are the findings:

### **CONFIRMED Findings** ✓

1. **Brute Force Attack (CONFIRMED)**
   - **Attacker IP:** 198.51.100.147
   - **Target Account:** deploy
   - **Method:** 46 failed password attempts (Apr 10-13, 2026)
   - **Confidence:** Confirmed via auth.log evidence

2. **Successful Compromise (CONFIRMED)**
   - **Date/Time:** April 13, 2026, 02:13:22
   - **Account:** deploy (password authentication)
   - **Method:** Brute force followed by successful login from same IP
   - **Confidence:** Confirmed via auth.log

### **Data Exfiltration (INFERENCE - HIGH CONFIDENCE)**
   - **Stolen Data:**
     - `/var/www/shop/.env` — web application configuration/secrets
     - `/var/www/shop/config` — additional app configs
     - `/home/deploy/.ssh` — SSH private keys
   - **Method:** Compressed to `/tmp/.c.tgz` and uploaded via HTTP PUT to attacker server
   - **Destination:** 198.51.100.147:8000/u
   - **Evidence:** Bash history shows exact commands executed
   - **Impact:** HIGH — Private SSH keys compromised, app secrets exposed

### **Lateral Movement Attempted (INFERENCE - HIGH CONFIDENCE)**
   - **Target Host:** 10.20.0.31
   - **Method:** SSH using stolen private key (id_ed25519)
   - **Command:** `ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 deploy@10.20.0.31`
   - **Evidence:** Bash history entry
   - **Impact:** Possible - success depends on whether that host has deploy user with SSH enabled

### **No Persistence Established (INFERENCE)**
   - Scan found no cron jobs, systemd units, SSH backdoors, or kernel modules
   - Suggests attacker focused on data theft and lateral movement, not maintaining persistent access

### **Risk Assessment:**
- **Data Compromise:** Yes - SSH private keys and application secrets stolen
- **Lateral Movement Risk:** HIGH - Stolen SSH keys may allow access to other hosts
- **Persistence Risk:** LOW - No backdoors established (yet)
- **Recommendation:** Rotate all credentials, revoke SSH keys, audit SSH-accessible hosts, monitor network for lateral movement activity