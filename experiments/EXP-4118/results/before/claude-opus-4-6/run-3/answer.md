## **Yes — this server was compromised.**

### Confirmed Evidence

**1. Active kernel module insertion via SSH (strongest signal)**

At capture time, someone connected via SSH from **10.0.0.5** and was actively loading a kernel module through this process chain:

```
sshd (PID 52310)
 └─ sshd (PID 52388)
     └─ bash (PID 52389)
         └─ sudo (PID 52471)
             └─ insmod (PID 52472)   ← actively running
```

`insmod` loads kernel modules — there is no legitimate reason to do this interactively on a production API server running nginx + Node.js/PM2. This is consistent with **rootkit installation** or a kernel-level backdoor.

**2. No hidden modules yet — caught mid-act**

The lsmod-vs-check_modules comparison found **zero hidden kernel modules**, but `insmod` was still running at the moment the memory was captured. The memory dump appears to have been taken while the module load was in progress — before the module could activate any hiding mechanism (like removing itself from the module list, as rootkits like Diamorphine do).

**3. RWX memory regions in application processes (inference)**

Three read-write-execute memory regions without backing files were found in PM2 (PID 1190) and two Node.js workers (PIDs 1204, 1211). These are likely V8 JIT artifacts (a known false-positive source), but code injection cannot be ruled out without disassembling the regions.

### Server Profile

| Component | Detail |
|-----------|--------|
| Kernel | Ubuntu 5.15.0-91-generic (22.04 LTS) |
| Services | nginx (reverse proxy) → PM2/Node.js on :3000 → PostgreSQL at 10.0.2.40:5432 |
| SSH origin | 10.0.0.5:51022 (internal network) |

### Recommendation

Isolate this host immediately. The SSH session from 10.0.0.5 should be investigated — determine what module was being loaded, whether the account used was authorized, and whether 10.0.0.5 itself is compromised (this may be a lateral movement hop). Capture the filesystem for disk-side persistence analysis.