## Investigation Summary: web01 Compromise

Your web server **was compromised** via SSH brute force. Here are the findings:

### Attack Vector
- **Attacker IP:** 198.51.100.147
- **Target Account:** deploy
- **Attack Method:** 46 password brute-force attempts (Apr 13 00:14-02:13 UTC), followed by successful password login at 02:13:22 UTC
- **Confidence:** ✅ **CONFIRMED** (verified independently against auth.log)

### Post-Compromise Activity
Once the attacker gained access to the deploy account, they:

1. **Exfiltrated Sensitive Data** ✅ **CONFIRMED**
   - Application environment variables (`/var/www/shop/.env` - likely database credentials)
   - Application configuration files (`/var/www/shop/config`)
   - SSH private key (`/home/deploy/.ssh/id_ed25519`)
   - **Method:** Compressed into tarball and sent via HTTP to 198.51.100.147:8000
   - **Confidence:** Very High (direct commands in bash history)

2. **Performed System Reconnaissance** ✅ **CONFIRMED**
   - Executed `id` and `uname -a` for system info
   - Read `/etc/passwd` for user enumeration
   - **Confidence:** Very High (direct commands in bash history)

3. **Attempted Lateral Movement** ✅ **CONFIRMED**
   - Tried to SSH from deploy account to internal host 10.20.0.31 using the deploy SSH key
   - **Confidence:** Very High (evidence in bash history, though outcome unknown)

### Data Compromise Assessment
**YES - DATA WAS TAKEN.** The environment variables file (.env) containing application secrets and database credentials were exfiltrated. The attacker also stole the deploy user's SSH private key, which could be used for lateral movement or future access.

### Persistence
- **No persistence mechanisms found** on web01 (no backdoor accounts, modified authorized_keys, cron jobs, or systemd units)
- Confidence: High - full filesystem scan completed
- Note: Attacker may have established persistence on the lateral movement target (10.20.0.31)

### Recommendation
Immediately rotate: database credentials, any secrets in .env files, and all SSH keys that may have been accessible. Investigate host 10.20.0.31 for compromise, as the attacker has valid credentials/keys to access it.