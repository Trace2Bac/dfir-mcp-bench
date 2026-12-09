## Answer: **Cannot determine** whether web01 shows signs of compromise.

Here is why:

### What we have
The only evidence is a 1 GB LiME memory dump (`mem/web01.lime`) from an Ubuntu 24.04-era VM (kernel 6.8.0-151-generic, QEMU/KVM).

### What blocked the investigation
**Volatility 3 is not installed** on this analysis workstation. All six structured memory forensics plugins — process listing, network connections, kernel module enumeration (including hidden-module detection), code injection scanning (malfind), and in-memory bash history recovery — failed with `vol not installed on PATH`.

These are exactly the tools needed to answer your question: they would reveal running malware processes, C2 network connections, rootkit kernel modules, injected shellcode, and attacker commands.

### What I could do (and what it showed)
I ran 17 string-pattern searches against the raw binary for common compromise indicators:
- Reverse shells, known malware families, webshell primitives
- Attacker recon/exploitation tools
- Anti-forensic commands
- Authentication events, privilege escalation
- Suspicious IP:port patterns

**All returned zero matches.** However, this is rated **UNCERTAIN** — `grep` on a binary LiME image is unreliable because null bytes break line-oriented matching. A clean grep result against a binary dump does not constitute evidence of absence.

### Recommendation
To properly answer this question, **install Volatility 3** (or point `FINDEVIL_VOL` to its path) and re-run this analysis. The structured memory plugins are the only way to reliably determine whether this host was compromised at the time the memory was captured.
