Based on my forensic analysis of this Windows Server 2012 R2 domain controller memory image, **YES** - there is suspicious autostart persistence:

## Suspicious Findings:

**YES**

### Suspicious Autostart Artifacts Identified:

**Two obfuscated registry keys in HKEY_LOCAL_MACHINE\SOFTWARE (created during the compromise window):**

1. **Key Name:** `9sEoCawv`
   - **Last Write Time:** 2020-09-19 03:30:01 UTC
   - **Status:** Suspicious obfuscated key name

2. **Key Name:** `CTzcLy6E`
   - **Last Write Time:** 2020-09-19 03:29:35 UTC  
   - **Status:** Suspicious obfuscated key name

### Supporting Evidence of Compromise:

- **spoolsv.exe** (Print Spooler) was restarted at 2020-09-19 03:29:40 UTC - coinciding exactly with the registry key creation timestamps
- **coreupdater.ex** (suspicious process, not a legitimate Windows executable) was executed at 03:56:37 UTC and exited at 03:56:52 UTC
- Both suspicious processes execute before the memory capture at 04:39:59 UTC
- The string "coreupdater" was found resident in svchost.exe memory

### Assessment:

The two randomly-named registry keys (9sEoCawv, CTzcLy6E) are extremely unusual - normal registry keys use descriptive names like "Run," "RunOnce," "Services," etc. These obfuscated names combined with timestamps matching a Print Spooler restart and execution of a fake "coreupdater" process strongly indicate **malicious autostart persistence was installed on this domain controller**, likely exploiting the Windows Print Spooler service.