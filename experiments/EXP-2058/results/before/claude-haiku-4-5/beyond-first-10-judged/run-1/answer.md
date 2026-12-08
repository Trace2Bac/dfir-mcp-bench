## Investigation Summary

**web01 was successfully compromised via SSH brute force, and sensitive data was exfiltrated.**

---

### **CONFIRMED FINDINGS**

#### **Initial Access: Brute-Force SSH Attack**
- **Confidence: CONFIRMED** ✓
- 46 failed password attempts against the `deploy` user from external IP **198.51.100.147** between April 10-13
- Successful password login to `deploy` account on **April 13, 02:13:22** immediately following brute-force campaign
- **Why confident:** Auth log shows exact attack sequence with line-number provenance; pattern is unambiguous

#### **Post-Compromise Activity**
- **Confidence: CONFIRMED** ✓
- Attacker executed system reconnaissance: `id`, `uname -a`, `cat /etc/passwd`
- **Evidence:** deploy user's shell history, lines 14-16

#### **Data Exfiltration: YES**
- **Confidence: CONFIRMED** ✓
- **Specific data stolen:**
  1. `/var/www/shop/.env` — environment file (likely contains database credentials)
  2. `/var/www/shop/config` — configuration files (may contain API keys, secrets)
  3. `/home/deploy/.ssh` — SSH private keys (enables lateral movement)
  
- **Exfiltration method:** tar archive created, then HTTP PUT to attacker server at **198.51.100.147:8000/u**
- **Cover-up:** Archive deleted after transmission
- **Evidence:** deploy user's shell history, lines 19-21

#### **Lateral Movement Attempt**
- **Confidence: CONFIRMED** ✓
- SSH connection attempt to internal host **10.20.0.31** as `deploy` user using stolen SSH key
- **Evidence:** shell history line 23

---

### **Impact Assessment**

| Data Element | Severity | Impact |
|---|---|---|
| `.env` file | 🔴 CRITICAL | Database credentials likely compromised |
| SSH private keys (`/home/deploy/.ssh`) | 🔴 CRITICAL | Enables lateral movement within internal network |
| Config files | 🟠 HIGH | May contain API keys, internal service endpoints |

**Data loss classification:** **YES — CONFIRMED data exfiltration**

The attacker obtained credentials and SSH keys that enable:
- Unauthorized access to the application database
- Lateral movement to other internal systems (attempted connection to 10.20.0.31)
- Potential privilege escalation if keys allow sudo access elsewhere

---

### **Timeline**
- **Apr 10-13:** Brute-force campaign (46 attempts)
- **Apr 13, 02:13:22:** Successful compromise
- **Apr 13, ~02:14-02:16:** Recon, archival, and exfiltration to 198.51.100.147
- **Post-incident:** Attacker attempted lateral movement (10.20.0.31)