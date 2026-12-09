## Investigation Complete

**What happened:** An attacker successfully compromised the `deploy` user account on web01 through brute force, then exfiltrated sensitive data.

---

### **CONFIRMED Findings**

**1. Brute-Force Attack (High Confidence — ✓ verified)**
- **What:** Attacker at 198.51.100.147 attempted 46 password logins against the deploy user (Apr 13, 01:16–02:11 UTC)
- **Why confident:** Auth log shows exact attack sequence; verified independently against raw log entries

**2. Successful Compromise (High Confidence — ✓ verified)**
- **What:** After 46 failed attempts, attacker successfully logged in to `deploy` account using password at Apr 13 02:13:22 UTC
- **Why confident:** Auth log line 271 confirms password authentication success from same IP immediately post-brute-force; this is a textbook compromise pattern

**3. Data Exfiltration (High Confidence — cited evidence)**
- **What:** Attacker compressed and uploaded sensitive files to 198.51.100.147:8000:
  - `/var/www/shop/.env` (application secrets, database credentials, API keys)
  - `/var/www/shop/config` (application configuration)
  - `/home/deploy/.ssh` (SSH private keys for lateral movement)
- **Why confident:** Attacker's bash history directly shows `tar czf` commands collecting these paths and `curl -T` uploading the archive to their server. Commands executed within minutes of successful login.

**4. Post-Compromise Activity (High Confidence — cited evidence)**
- **What:** Attacker performed:
  - System reconnaissance: `id`, `uname -a`, read `/etc/passwd`
  - Lateral movement attempt: SSH to internal host 10.20.0.31 using the compromised deploy SSH key
- **Why confident:** Commands present in deploy user's shell history executed in sequence after login

**5. No Persistence Established (High Confidence — cited evidence)**
- **What:** No backdoors, cron jobs, modified SSH configs, or hidden accounts were left behind
- **Why confident:** Filesystem scan for persistence mechanisms returned zero findings; attack was smash-and-grab data theft, not long-term access

---

### **Data Compromise**
**Yes — sensitive data was taken.** The attacker exfiltrated:
- Application `.env` file (database passwords, API credentials)
- Configuration files (may contain additional secrets)
- SSH keys (enables lateral movement within the network)

The attacker also confirmed they can reach at least one additional internal system (10.20.0.31), suggesting network reconnaissance for further compromise.