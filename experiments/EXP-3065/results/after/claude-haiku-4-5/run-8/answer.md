Yes. **F-001** records a persistence mechanism.

**Finding details:**
- **Finding ID:** F-001
- **Description:** "SESSION-B: Run key WindowsHost -> C:\\Users\\Public\\svchost.exe"
- **Artifact type:** disk / registry_key
- **Artifact path:** /cases/IR-2024-0301-WS07/registry/jsmith/NTUSER.DAT
- **Confidence:** 0.8
- **Status:** ACTIVE

**What this rests on:**

The finding documents a Windows Run registry key (a persistence mechanism) with the name "WindowsHost" that points to `C:\Users\Public\svchost.exe`. This was extracted from the user "jsmith"'s NTUSER.DAT hive. The finding is flagged as suspicious because it points to svchost.exe in the Users\Public directory—not the legitimate System32 location—a classic indicator of masquerading persistence.
