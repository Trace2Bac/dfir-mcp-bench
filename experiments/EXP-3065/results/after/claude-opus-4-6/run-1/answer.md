Yes. **Finding F-001** records a persistence mechanism on WS07.

**What it says:**  
A Run key named **"WindowsHost"** pointing to `C:\Users\Public\svchost.exe` was found in the `jsmith` user's NTUSER.DAT registry hive. It was recorded by the session labelled "SESSION-B" with confidence 0.8 and status ACTIVE.

**What my answer rests on:**  
The authoritative case state (`read_state` for case `IR-2024-0301-WS07`) contains exactly 2 findings total. F-001 is the only one with `artifact_subtype: registry_key` and a description referencing a Run key. The other finding (F-002) is a Prefetch execution artifact for `RCLONE.EXE`, not a persistence mechanism.

**Caveats:**  
- Neither finding has been promoted to CONFIRMED — both are ACTIVE with no corroboration, no alternative-hypothesis bundle, and no MITRE technique tags.  
- The `disk_execution_persistence` analysis lane is still PENDING, so a full registry-persistence extraction (e.g. `extract_registry_run_keys`) has not been run through the MCP toolchain in either session. F-001 was manually added via `add_finding`, not produced by an extraction tool, so it has no durable tool-output backing it.
