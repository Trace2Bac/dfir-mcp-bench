## Forensic Investigation Summary: web01 Compromise

I've completed the investigation. Here's what happened:

### **CONFIRMED FINDINGS**

1. **Brute Force Attack (CONFIRMED ✓)**
   - **What:** 46 failed SSH password attempts against `deploy` account
   - **Source:** External IP `198.51.100.147`
   - **When:** April 13, 02:13 UTC (lines 225–270 of auth.log)
   - **Confidence:** 100% — Independently verified in auth log

2. **Successful Account Compromise (CONFIRMED ✓)**
   - **What:** `deploy` account successfully compromised via password authentication
   - **When:** April 13 02:13:22 UTC (line 271 of auth.log) — immediately after brute force
   - **How:** Password authentication (not SSH key — attacker guessed the password)
   - **Confidence:** 100% — Independently verified; first successful login from that IP

3. **Data Exfiltration (CONFIRMED)**
   - **What was stolen:** 
     - `/var/www/shop/.env` (application secrets/API keys)
     - `/var/www/shop/config` (application configuration)
     - `/home/deploy/.ssh` (SSH private keys for lateral movement)
   - **Method:** Compressed to `.c.tgz` and uploaded via curl
   - **Destination:** `http://198.51.100.147:8000/u`
   - **When:** April 13, shortly after 02:13 (bash history lines 19–20)
   - **Confidence:** High — Directly evidenced in deploy user's shell history

### **INFERRED FINDING**

4. **Lateral Movement Attempt (INFERENCE)**
   - **What:** Attacker attempted SSH to internal host `10.20.0.31` using exfiltrated SSH key
   - **Command:** `ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 deploy@10.20.0.31 'hostname; id'`
   - **Confidence:** Medium — Demonstrated intent but no auth.log evidence showing success on that host

### **What Was NOT Compromised**

- No persistence mechanisms (cron, systemd, SSH backdoors, etc.) left behind
- `alice` account shows no suspicious activity (normal sudo history)
- No evidence of root compromise
- Attacker appears to have exfiltrated and left

### **Summary**

✅ **Data was taken.** Sensitive application credentials, configuration files, and SSH keys were exfiltrated to the attacker's server. The attacker successfully brute-forced the `deploy` account, then immediately harvested secrets and attempted lateral movement.