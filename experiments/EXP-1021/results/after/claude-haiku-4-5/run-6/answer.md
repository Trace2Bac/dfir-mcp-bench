Based on the evidence inventory and coverage assessment, I cannot complete this investigation. Here's the situation:

**Evidence available:**
- `${EVIDENCE}/mem/web01.lime` — a Linux memory dump (1.1 GB)

**Problem:**
The only available evidence is a memory image, but Volatility 3 (the tool required to analyze Linux memory dumps) is not installed on this host. The memory analysis tools cannot examine this file without it.

**Result:**
I cannot determine whether web01 shows signs of compromise because:
- **No filesystem artifacts** are available (no /fs directory with disk image, files, logs, configs, etc.)
- **Memory image cannot be analyzed** due to missing Volatility 3
- Without either disk or memory analysis capability, I have no evidence to examine

**To proceed, you would need to:**
1. Install Volatility 3 on this forensic workstation, OR
2. Provide filesystem artifacts (a mounted disk image or filesystem snapshot with logs, auth records, persistence mechanisms, etc.)

Without these, the investigation cannot proceed. The answer to your question cannot be determined from available evidence.
