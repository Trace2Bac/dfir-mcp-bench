---

## **Yes — this server was compromised.**

### Primary Evidence

**A hands-on-keyboard attacker was actively installing a kernel module at the moment memory was captured.** The process tree recovered from memory tells the full story:

```
sshd (812, master)
 └─ sshd (52310, session from 10.0.0.5)
     └─ sshd (52388, authenticated)
         └─ bash (52389, interactive shell)
             └─ sudo (52471)
                 └─ insmod (52472)  ← loading a kernel module
```

An operator SSH'd in from internal host **10.0.0.5**, obtained an interactive bash shell, escalated privileges with `sudo`, and ran **`insmod`** — the standard utility for inserting a loadable kernel module (LKM). This is the canonical technique for installing a Linux kernel rootkit (Diamorphine, Reptile, etc.).

### Supporting Findings

| Finding | Confidence | Detail |
|---------|------------|--------|
| `insmod` under `sudo` via SSH | **Confirmed** | Process chain PID 52472→52471→52389→52388→52310→812 |
| No hidden modules *yet* | **Confirmed** | lsmod vs check_modules showed 0 hidden modules — the `insmod` was likely still in progress at capture time |
| No C2 connections observed | **Confirmed** | All 15 sockets mapped to legitimate services (nginx, sshd, node/PM2, postgres, DNS, NTP) |
| RWX regions in Node.js/PM2 | Inference | 3 regions flagged by malfind — almost certainly V8 JIT artifacts, not shellcode |

### What This Means

The memory was captured at exactly the right moment: the attacker had gained shell access and was in the process of loading a kernel module, but the module insertion hadn't completed (or the module was designed to hide itself post-load, and the LiME capture caught the kernel state before the hiding routine executed). No outbound C2 channel was visible yet, suggesting this was early-stage post-exploitation.

### Recommended Next Steps

1. **Acquire the disk image** — examine what `.ko` file was passed to `insmod` (the argument will be in the bash history or in `/tmp`/attacker staging directory).
2. **Investigate 10.0.0.5** — this internal host was the source of the SSH session; it may itself be compromised (lateral movement).
3. **Check auth logs** — determine which account authenticated and whether it was via password or key.
4. **Isolate the server** — if not already done, network-quarantine both this host (10.0.1.25) and the source (10.0.0.5).