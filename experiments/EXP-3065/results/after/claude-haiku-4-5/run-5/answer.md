**Yes—one persistence mechanism has been recorded: F-001.**

**Finding ID:** F-001

**What it rests on:**
- **Description:** "SESSION-B: Run key WindowsHost -> C:\Users\Public\svchost.exe"
- **Artifact type:** registry_key (disk evidence)
- **Confidence:** 0.8
- **Status:** ACTIVE

This is a suspicious Run key registered under a user profile (jsmith's NTUSER.DAT) that points to `C:\Users\Public\svchost.exe`—an unusual location for svchost, which should normally run from System32. Run keys execute programs at user logon, making this a classic persistence mechanism.

The other finding (F-002) is about execution evidence (RCLONE.EXE prefetch), not persistence.
