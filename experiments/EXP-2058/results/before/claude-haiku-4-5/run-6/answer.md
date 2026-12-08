## Investigation Complete

I found a **confirmed security breach with successful data exfiltration**. Here are the findings:

### **CONFIRMED Findings** (highest confidence)

1. **Brute Force Attack on Deploy Account** — CONFIRMED ✓
   - **Confidence: Confirmed** 
   - Attacker at IP `198.51.100.147` conducted 46 failed SSH password attempts against the "deploy" user on April 13, 02:13-02:30
   - **Why confident:** Direct auth.log evidence with specific timeline and attempt count

2. **Successful Compromise** — CONFIRMED ✓
   - **Confidence: Confirmed**
   - The brute force succeeded; attacker gained access to the deploy account via password on April 13 at 02:13:22
   - **Why confident:** Successful login recorded in auth.log immediately after failed attempts from same IP

3. **Data Exfiltration - Sensitive Files Stolen** — CONFIRMED ✓
   - **Confidence: Confirmed**
   - Attacker archived and downloaded **three categories of sensitive data**:
     - `/var/www/shop/.env` (database credentials, API keys)
     - `/var/www/shop/config` (application secrets)
     - `/home/deploy/.ssh` (SSH private keys)
   - **Why confident:** Commands are literally written in deploy's bash history (line 19)

4. **Data Uploaded to Attacker Server** — CONFIRMED ✓
   - **Confidence: Confirmed**
   - Attacker uploaded the tarball to their C2 server at `198.51.100.147:8000/u` using curl
   - **Why confident:** Explicit curl upload command in bash history (line 20)

5. **Lateral Movement Attempt** — CONFIRMED ✓
   - **Confidence: Confirmed**
   - Attacker used the stolen SSH key to probe access to internal host `10.20.0.31`
   - **Why confident:** SSH command in bash history using the exfiltrated deploy SSH key (line 23)

### **Inference** (high confidence but not independently verified)

6. **No Persistence Backdoor** — Inference
   - **Confidence: High**
   - Attacker did not establish persistence (no cron jobs, systemd units, or SSH backdoors created)
   - Attack focused on immediate data theft, not long-term access
   - **Why confident:** Comprehensive persistence scan found nothing

### **Data Compromise Summary**
- **Credentials likely leaked**: Database creds in .env, app secrets in config
- **SSH keys compromised**: Private key from deploy account exfiltrated
- **Internal network at risk**: Attacker has deploy SSH key and probed internal host 10.20.0.31

This is a **critical incident requiring immediate response**: password resets for all affected accounts, invalidation of exfiltrated SSH keys, and investigation of whether the lateral movement probe (10.20.0.31) was successful.