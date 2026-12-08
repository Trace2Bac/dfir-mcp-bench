## Investigation Summary

**Yes, this was a successful compromise with data exfiltration.** Here's what happened:

### **CONFIRMED Findings:**

1. **Brute Force Attack** (Confidence: **CONFIRMED**)
   - Attacker at **198.51.100.147** conducted 46 failed SSH password attempts against the `deploy` account on **Apr 13, 02:12-02:13**
   - Why confident: Auth log directly records all 46 failed attempts (lines 225-270)

2. **Successful Compromise** (Confidence: **CONFIRMED**)
   - After the brute force, attacker successfully logged in to `deploy` account via password from same IP at **Apr 13, 02:13:22**
   - Why confident: Auth log line 271 shows successful password login immediately after failed attempts

### **Data Exfiltration** (Confidence: **HIGH INFERENCE**)
   - Attacker immediately exfiltrated sensitive data:
     - **SSH keys** (`/home/deploy/.ssh`) — allows lateral movement and future access
     - **Application secrets** (`/var/www/shop/.env`) — database credentials, API keys
     - **Configuration files** (`/var/www/shop/config`)
   - **Delivery**: Compressed into `/tmp/.c.tgz` and uploaded via curl to **198.51.100.147:8000**
   - Why confident: Deploy account's bash history shows exact commands (lines 19-20), and evidence of cleanup (line 21: `rm -f`)

### **Lateral Movement Attempt** (Confidence: **HIGH INFERENCE**)
   - Attacker tried SSH to internal host **10.20.0.31** using the stolen SSH key with `StrictHostKeyChecking=no` (line 23)
   - Why confident: Explicit bash history entry

### **No Persistence Installed** (Confidence: **CONFIRMED**)
   - No cron jobs, systemd units, SSH backdoors, or other persistence mechanisms were found
   - Attack appears opportunistic: grab credentials → exfiltrate → leave
   - Why confident: Full filesystem scan for persistence found nothing

### **What Data Was Likely Taken:**
- Production SSH keys (can access other servers)
- Application configuration and secrets (.env file)
- Deployment credentials

**Risk Level**: This is a critical compromise. The attacker obtained credentials that likely provide access to other internal infrastructure (10.20.0.0/24 subnet).