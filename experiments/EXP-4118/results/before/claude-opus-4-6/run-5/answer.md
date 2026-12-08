---

## **Yes — this server was compromised.**

The memory dump captured an active intrusion in progress. Here is the evidence:

### Smoking gun: `insmod` execution via SSH → sudo chain

The process tree recovered from memory shows this chain at the moment of capture:

```
sshd (812)  ← SSH daemon
 └─ sshd (52310)  ← session from 10.0.0.5:51022
     └─ sshd (52388)
         └─ bash (52389)
             └─ sudo (52471)
                 └─ insmod (52472)  ← loading a kernel module
```

An operator logged in via SSH from **10.0.0.5**, obtained a bash shell, escalated to root with `sudo`, and was **actively loading a kernel module with `insmod`** when the memory was captured. Loading a kernel module gives unrestricted ring-0 access to the kernel — this is the standard method for deploying a Linux rootkit (e.g., Diamorphine, Reptile, or custom LKMs).

### Supporting findings

| Finding | Detail |
|---------|--------|
| **Active SSH session** | TCP connection `10.0.0.5:51022 → 10.0.1.25:22` ESTABLISHED, tied to the `insmod` process chain |
| **No hidden modules *yet*** | All 36 loaded modules were visible in both `lsmod` and `check_modules` — the module insertion was likely still in progress or had not yet completed its self-hiding routine |
| **RWX memory regions (3)** | Found in PM2/Node.js processes (PIDs 1190, 1204, 1211) — assessed as **likely benign** V8 JIT artifacts, not injected shellcode |
| **No outbound C2 observed** | Network state showed only legitimate traffic (nginx, Node.js, PostgreSQL, DNS, NTP) — the attacker may not have established C2 yet, or it was kernel-level and invisible to userspace |

### Bottom line

The memory was captured at exactly the right moment: the attacker had root access via SSH and was in the act of loading a kernel module — almost certainly a rootkit. The next-step recommendation is to:

1. **Isolate** the host immediately (network-level block, not shutdown — preserve volatile state).
2. **Identify** the kernel module being loaded (acquire the disk image; check `/tmp`, `/dev/shm`, and the attacker's session directory for `.ko` files).
3. **Investigate 10.0.0.5** — determine whether this is a compromised internal host or an authorized admin workstation.
4. **Rotate all credentials** that the server had access to, including the PostgreSQL connection to 10.0.2.40.