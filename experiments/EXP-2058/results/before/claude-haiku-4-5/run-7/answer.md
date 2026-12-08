## Investigation Complete ✅

I've analyzed the compromised Ubuntu web server (web01) and confirmed a successful breach. Here's what happened:

### **CONFIRMED FINDINGS:**

**1. Brute-Force Attack (CONFIRMED - HIGH CONFIDENCE)**
- **Attacker IP:** 198.51.100.147
- **Target:** deploy user account
- **Activity:** 46 failed password attempts over ~2 minutes (Apr 13 02:11-02:13)
- **Outcome:** Password cracked

**2. Account Compromise (CONFIRMED - HIGH CONFIDENCE)**
- **User compromised:** deploy
- **Authentication method:** Password (after brute force)
- **Login timestamp:** Apr 13 02:13:22
- **Session duration:** ~24 minutes (until 02:37:42)

**3. Data Exfiltration (CONFIRMED - HIGH CONFIDENCE)**
- **YES, data was taken.** Attacker exfiltrated three critical categories:
  - **Environment variables:** `/var/www/shop/.env` (likely database credentials, API keys)
  - **Application config:** `/var/www/shop/config` (sensitive settings)
  - **SSH private keys:** `/home/deploy/.ssh` (enables lateral movement)
- **Method:** Archived as /tmp/.c.tgz and uploaded via curl to attacker's server at **198.51.100.147:8000**

**4. System Reconnaissance (CONFIRMED - HIGH CONFIDENCE)**
- Executed `id`, `uname -a`, and read `/etc/passwd` for target mapping

**5. Lateral Movement Attempt (CONFIRMED - HIGH CONFIDENCE)**
- Attacker attempted to pivot to internal host **10.20.0.31** using the stolen SSH key

**6. No Persistence (CONFIRMED - HIGH CONFIDENCE)**
- No backdoor accounts, cron jobs, rootkits, or other persistence mechanisms were installed
- Suggests attacker prioritized rapid data extraction over maintaining access

### **Impact Assessment:**
- **Data breach severity:** HIGH — Application secrets, database credentials, and SSH keys compromised
- **Internal network risk:** HIGH — Private SSH keys enable lateral movement to internal hosts
- **Immediate actions needed:** Rotate all credentials in .env, reset deploy user password, audit 10.20.0.31 for compromise, review SSH key usage across internal infrastructure