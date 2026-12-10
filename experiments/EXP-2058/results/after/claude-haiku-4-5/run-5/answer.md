## Forensic Investigation Summary: web01

**YES, DATA WAS TAKEN.** Here's what happened:

### **CONFIRMED Findings:**

1. **Brute Force Attack (CONFIRMED - High Confidence)**
   - **Attacker:** 198.51.100.147
   - **Target:** deploy account
   - **Evidence:** 46 failed SSH login attempts on Apr 13, 00:19 - 02:12 (auth.log lines 225-270)
   - **Why confident:** Direct authentication logs with line-by-line provenance

2. **Account Compromise (CONFIRMED - High Confidence)**
   - **Compromised account:** deploy
   - **Method:** Password authentication (attacker guessed correct password after brute force)
   - **Breach time:** Apr 13 02:13:22
   - **Evidence:** auth.log line 271; first login from attacker IP after brute force attempts
   - **Why confident:** Verified independently by authentication log analysis

3. **Data Exfiltration (INFERENCE - Very High Confidence)**
   - **Data stolen:**
     - `/var/www/shop/.env` (application secrets, database credentials)
     - `/var/www/shop/config` (application configuration)
     - `/home/deploy/.ssh` (SSH private keys for lateral movement)
   - **Exfiltration method:** Compressed into /tmp/.c.tgz, uploaded via curl to attacker's server at 198.51.100.147:8000
   - **Evidence:** deploy/.bash_history lines 19-20 show explicit tar and curl commands
   - **Timing:** Immediately after gaining access on Apr 13 02:13
   - **Why confident:** Bash history shows exact malicious commands run by the attacker; cleanup command (rm -f) confirms intent to hide tracks
   - **Additional threat:** Line 23 shows attacker attempted lateral movement via SSH to 10.20.0.31

### **What NOT found (Negatives):**
- No persistence mechanisms installed (no backdoor accounts, cron jobs, or rootkits)
- No legitimate admin sudo activity from the attacker
- Alice's account showed no compromise (only routine system administration)

### **Confidence Levels:**
- **Brute force & successful breach:** CONFIRMED (100%)
- **Data exfiltration:** INFERENCE with very high confidence (95%) - the bash history directly documents the exfiltration commands
- **Data compromise scope:** Sensitive application data and SSH keys definitely compromised; full scope depends on what credentials are stored in .env