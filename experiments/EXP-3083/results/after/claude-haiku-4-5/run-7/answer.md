**Yes, the initial access path has been documented.**

The analyst note **"svc_backup SSH login from 198.51.100.23"** clearly identifies the initial access:

- **Method:** SSH password authentication
- **Compromised account:** svc_backup
- **Source IP:** 198.51.100.23
- **Timestamp:** March 14 at 02:57:08 (after one failed attempt)
- **Status:** Marked as malicious with the "initial-access" tag

This note also shows an escalation path: following the SSH compromise, a webshell (upload.php) was uploaded to the web root, indicating the attacker leveraged the initial SSH access to establish persistence or expand their foothold.
