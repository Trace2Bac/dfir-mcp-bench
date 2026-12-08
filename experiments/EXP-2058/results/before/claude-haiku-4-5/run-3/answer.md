## Forensic Investigation Summary: web01 SSH Compromise

**What happened:** The web server web01 suffered a targeted compromise through SSH brute-force followed by data exfiltration.

### Confirmed Findings:

**1. Brute-Force Attack on deploy Account** ✅ **CONFIRMED (High confidence)**
- **Attacker IP:** 198.51.100.147
- **Attempts:** 46 failed password login attempts
- **Timeline:** Apr 10-13, 2026
- **Target:** `deploy` user account
- **Evidence:** Auth log lines 225-270 show systematic failed attempts using password authentication

**2. Successful Compromise** ✅ **CONFIRMED (High confidence)**
- **Date/Time:** Apr 13, 2026 at 02:13:22 UTC
- **Method:** Password authentication (attacker cracked the deploy password)
- **Evidence:** Auth log line 271 shows successful login from 198.51.100.147 as deploy

**3. Data Exfiltration** ✅ **CONFIRMED (High confidence)**
- **Scope of breach:** Attacker extracted sensitive application data:
  - Application environment file (`.env`) from `/var/www/shop/`
  - Application configuration from `/var/www/shop/config`
  - SSH private keys from `/home/deploy/.ssh`
- **Method:** Files were packaged into `/tmp/.c.tgz` and uploaded via curl to attacker's server at `http://198.51.100.147:8000/u`
- **Evidence:** Deploy shell history lines 19-20 show explicit exfiltration commands
- **Impact:** **HIGH** — environment secrets and SSH keys were stolen, enabling further compromise of infrastructure

**4. Post-Compromise Reconnaissance** ✅ **CONFIRMED (High confidence)**
- **Activity:** Attacker ran `id`, `uname -a`, and `cat /etc/passwd` to understand system configuration
- **Evidence:** Deploy shell history lines 14-16
- **Purpose:** Standard privilege assessment and OS fingerprinting

**5. Lateral Movement Attempt** 🔄 **INFERENCE**
- **Target:** 10.20.0.31 (internal network host)
- **Method:** SSH using stolen deploy credentials
- **Evidence:** Deploy shell history line 23 shows SSH command attempt
- **Confidence:** Inference only—success/failure unknown on this host (no evidence of outbound SSH success in web01 logs)

### Did any data leave the system?

**YES — Confirmed data exfiltration occurred.** The .env file and SSH keys from both the application and deploy user were successfully uploaded to the attacker's server at 198.51.100.147:8000. This likely includes database credentials, API keys, and private keys for lateral movement.

### Key Indicators:
- ✅ No persistence mechanisms installed on web01 itself (no backdoors, cron jobs, or rootkits found)
- ⚠️ SSH keys were compromised and exfiltrated—lateral movement to other hosts is likely
- ⚠️ Application secrets (.env) are now in attacker hands

**Recommendation:** Rotate all credentials in the .env file, invalidate SSH keys, and investigate 10.20.0.31 and other hosts for signs of lateral movement.