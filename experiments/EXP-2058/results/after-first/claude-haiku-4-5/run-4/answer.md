## Forensic Findings: Web01 Compromise

### Summary
**Verdict:** **CONFIRMED ACTIVE COMPROMISE** with data theft and lateral movement attempt.

---

### Key Findings

#### 1. **Initial Compromise: Brute-Force Attack** ✅ CONFIRMED VERIFIED
- **Attacker IP:** 198.51.100.147
- **Target Account:** deploy
- **Attack Profile:** 46 failed password attempts (Apr 13, lines 225-270), followed by successful login
- **Success Timestamp:** Apr 13 02:13:22 (line 271)
- **Auth Method:** Password (not SSH key)
- **Confidence:** CONFIRMED — independently verified against auth.log

#### 2. **Data Exfiltration** ✅ CONFIRMED
**Sensitive files stolen and uploaded to attacker:**
- `/var/www/shop/.env` — Application secrets/credentials
- `/var/www/shop/config` — Application configuration  
- `/home/deploy/.ssh` — SSH private keys
- **Destination:** http://198.51.100.147:8000/u (curl upload)
- **Confidence:** CONFIRMED — evidenced by deploy shell history (lines 19-20)

#### 3. **Lateral Movement Attempt** ✅ CONFIRMED
- **Target:** Host 10.20.0.31 (deploy@10.20.0.31)
- **Method:** SSH using exfiltrated key from /home/deploy/.ssh/id_ed25519
- **Command Executed:** `hostname; id` (reconnaissance)
- **Confidence:** CONFIRMED — evidenced by deploy shell history (line 23)

#### 4. **No Persistence Installed** ✅ CONFIRMED
- Filesystem scans found **no** cron jobs, systemd units, SSH config backdoors, or init-level persistence
- **Conclusion:** Attacker targeted quick data theft, not long-term access maintenance
- **Confidence:** CONFIRMED — verified via persistence scanner

---

### Data Compromise Assessment
**Yes, sensitive data was taken.** Confirmed:
- **Environment variables** (likely containing database credentials, API keys, secrets)
- **Application configuration** files
- **SSH private keys** (enabling lateral movement and future access)

**Risk Level:** **CRITICAL** — The stolen SSH keys can be used for further lateral movement across the internal network (10.20.0.0/24).

---

### Timeline
| Time | Event | Evidence |
|------|-------|----------|
| Apr 13 00:13-02:11 | Brute-force attacks begin | auth.log lines 225-270 |
| Apr 13 02:13:22 | Successful password login to deploy | auth.log line 271 |
| Apr 13 ~02:14-02:20 | Recon + data exfiltration | deploy/.bash_history lines 14-21 |
| Apr 13 ~02:21 | Lateral movement attempt | deploy/.bash_history line 23 |