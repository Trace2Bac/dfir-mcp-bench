## Investigation Complete

**What happened to web01:**

This Ubuntu web server was successfully compromised via SSH brute-force. Here's the attack sequence:

### **1. Initial Compromise (CONFIRMED ✓)**
- **IP 198.51.100.147** conducted 46 password-brute-force attempts against the **deploy** user account (Apr 13, 02:01-02:11)
- Successfully authenticated at **02:13:22** using a compromised password
- *Confidence: Confirmed — verified in auth.log*

### **2. Data Exfiltration (CONFIRMED)**
After gaining access, the attacker executed commands in the deploy shell to:
- **Compress sensitive data**: `.env` files (containing API keys/secrets), configuration files, and SSH private keys from `/var/www/shop/`
- **Upload to attacker infrastructure**: Sent the compressed archive to **198.51.100.147:8000** using HTTP curl
- **Cover tracks**: Deleted the local copy (`/tmp/.c.tgz`)
- *Confidence: Confirmed — bash history shows exact commands executed*

### **3. Attempted Lateral Movement (INFERENCE)**
- Used the deploy user's SSH private key to attempt access to internal host **10.20.0.31**
- *Confidence: Inference — command appears in history but success/failure not logged*

### **4. No Persistence (CONFIRMED)**
- No backdoor accounts, cron jobs, systemd units, or SSH keys were installed
- Attack was **data-focused**, not designed for long-term persistence

### **Data Stolen:**
✓ Application secrets (`.env` files)  
✓ Configuration files  
✓ SSH private keys (can enable lateral movement across the network)  

**Risk**: The attacker now has credentials and secrets that may allow further compromise of other internal systems (10.20.0.14, 10.20.0.22, 10.20.0.37, 10.20.0.31 visible in auth logs).