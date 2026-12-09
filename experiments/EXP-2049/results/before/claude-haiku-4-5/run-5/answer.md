## Analysis Complete

**Yes**, there are suspicious autostart entries on this compromised domain controller.

**Key Findings:**

**Suspicious Obfuscated Registry Keys (HKLM\SOFTWARE):**
- **9sEoCawv** — Created 2020-09-19 03:30:01
- **CTzcLy6E** — Created 2020-09-19 03:29:35

These random-looking key names are NOT standard Windows registry keys. They appear to be malware-created persistence mechanisms with obfuscated names, designed to hide malicious configurations.

**Suspicious Executed Programs (from UserAssist Registry):**

1. **coreupdater.exe** — `%windir%\system32\coreupdater.exe`
   - Execution Count: 3
   - Last Updated: 2020-09-19 03:56:37 (HIGHLY SUSPICIOUS — This is NOT a legitimate Windows system executable)

2. **setup64.exe** — `D:\setup64.exe`
   - Execution Count: 3 (with focus)
   - Runs from non-standard location (D:\ drive)

3. **cmd.exe** — `%windir%\system32\cmd.exe`
   - Execution Count: 1
   - Last Updated: 2020-09-19 03:26:20

4. **powershell.exe** — `%windir%\system32\WindowsPowerShell\v1.0\powershell.exe`
   - Execution Count: 3
   - Last Updated: 2020-09-18 03:50:37

**Timeline of Compromise:**
- 03:29:35 – 03:30:01: Malware creates obfuscated registry keys
- 03:39:47: Microsoft registry key modified (persistence configuration)
- 03:56:37: **coreupdater.exe** executed (the malicious payload)

The malicious "coreupdater.exe" coupled with the obfuscated registry keys strongly indicates this DC was compromised with persistence mechanisms designed to evade standard forensic detection.