## Summary: What Happened

**Confirmed findings (high confidence):**

1. **CONFIRMED:** Brute force attack on the `deploy` account from attacker IP `198.51.100.147`
   - 46 failed login attempts between Apr 13 00:00–02:00
   - The attack succeeded with a password login at 02:13:22 on Apr 13
   - **Confidence: Confirmed** — directly verifiable from authentication log structure

2. **CONFIRMED:** Successful compromise of the deploy account
   - Attacker gained access via password authentication (unusual — regular access uses SSH keys)
   - Single successful login from 198.51.100.147 after brute force, no other suspicious deploy logins detected
   - **Confidence: Confirmed** — login event verified in auth.log

**Data theft (high confidence inference):**

3. **Inference:** Sensitive data was exfiltrated
   - Attacker compressed and uploaded: `/var/www/shop/.env` (application secrets/credentials), `/var/www/shop/config`, and `/home/deploy/.ssh` (SSH keys)
   - Sent to attacker-controlled server at `198.51.100.147:8000/u`
   - **Why confident:** Shell history shows exact commands (`tar czf`, `curl -s -T`)
   - **Data taken:** At minimum, database credentials, API keys, and SSH private keys for lateral movement

4. **Inference:** Lateral movement attempted
   - Attacker tried to SSH from deploy to `10.20.0.31` using stolen SSH keys
   - Command: `ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 deploy@10.20.0.31`
   - **Impact unknown:** Cannot determine from this filesystem alone if 10.20.0.31 was compromised

5. **Inference:** No persistence backdoors
   - No cron jobs, systemd units, SSH authorized_keys, or rootkits installed
   - Attacker focused on quick data theft rather than establishing long-term access
   - **Implication:** Likely one-time opportunistic attack, though data breach is severe

**Timeline:** Apr 13, 02:13:22 UTC — attacker broke in and immediately stole data within the same session.