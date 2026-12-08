## Investigation Summary: web01 Compromise

**Yes, data was taken.** Here are the confirmed findings:

### **CONFIRMED: Brute Force Attack** 
**Confidence: High** — 46 failed password attempts on the `deploy` account from 198.51.100.147 between April 10-13, culminating in successful authentication on April 13 at 02:13:22. Verified in auth.log lines 225-271.

### **CONFIRMED: Account Compromise via Credential Stuffing** 
**Confidence: High** — The deploy account was successfully compromised using a password obtained through the brute force attack. The attacker authenticated from the same external IP (198.51.100.147) immediately after failed attempts, using password-based authentication rather than SSH keys.

### **CONFIRMED: Sensitive Data Exfiltration** 
**Confidence: High** — Post-compromise, the attacker executed commands to:
1. Compress `/var/www/shop/.env` (application secrets/database credentials)
2. Compress `/var/www/shop/config` (application configuration)
3. Compress `/home/deploy/.ssh` (SSH private keys)
4. Upload the archive to `198.51.100.147:8000` via curl

**Data taken: application secrets, configuration files, and SSH keys.**

### **CONFIRMED: Lateral Movement Attempt** 
**Confidence: High** — Using the stolen SSH key (`~/.ssh/id_ed25519`), the attacker attempted SSH access to internal host `10.20.0.31` with commands to gather system information (hostname, id). This indicates reconnaissance for further compromise.

### **Notable: No Persistence Installed** 
**Confidence: High** — No cron jobs, systemd units, or other persistence mechanisms were found on disk, suggesting the attacker cleaned up or relied on the stolen SSH keys for future access.

**Threat Level: Critical** — The attacker obtained database credentials and SSH keys, enabling further network compromise and data access beyond this single host.