## Investigation Complete

I found clear evidence of **successful compromise via SSH brute force**. Here's what happened:

### **CONFIRMED Findings**

1. **Brute Force Attack (CONFIRMED)**
   - **Attacker IP:** 198.51.100.147
   - **Targeted Account:** deploy
   - **Attempts:** 46 failed password attempts (Apr 13, 00:17–02:11)
   - **Confidence:** Very High — Log entries clearly show repeated authentication failures

2. **Successful Compromise (CONFIRMED)**
   - **Time:** Apr 13, 02:13:22
   - **Account:** deploy
   - **Method:** Password authentication
   - **Confidence:** Very High — Log explicitly shows successful login from attacker IP immediately after brute force

### **Inferred Evidence of Data Theft**

3. **Data Exfiltration (High Confidence)**
   - Attacker used deploy account to create a tar archive containing:
     - `/var/www/shop/.env` — Application secrets/credentials
     - `/var/www/shop/config` — Configuration files
     - `/home/deploy/.ssh` — SSH private keys
   - Uploaded archive to attacker server: `http://198.51.100.147:8000/u`
   - **Data Was Taken:** Yes—confirmed by upload command in deploy's bash history

4. **Lateral Movement Attempt (High Confidence)**
   - Attacker used deploy's SSH private key to attempt access to `10.20.0.31`
   - Disabled host key verification, suggesting reconnaissance of internal network
   - **Confidence:** High — Command clearly shows this in bash history

### **What Was NOT Compromised**
- No persistence mechanisms found (no backdoor accounts, cron jobs, rootkits, or modified SSH configs)
- Alice account showed no suspicious activity
- Attack appears to be a smash-and-grab operation, not a long-term foothold

### **Summary**
**Yes, data was taken.** The attacker breached the deploy account via weak/brute-forced password, then exfiltrated sensitive application secrets, configuration files, and SSH keys before cleaning up and attempting lateral movement.