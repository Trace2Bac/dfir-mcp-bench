**Yes — one persistence mechanism has been recorded as a finding.**

| Finding ID | Description |
|---|---|
| **F-001** | Run key `WindowsHost` → `C:\Users\Public\svchost.exe` (from jsmith's `NTUSER.DAT`) |

**What this rests on:** The authoritative case state (`state.json`) for case `IR-2024-0301-WS07` contains exactly 2 findings. F-001 (recorded by "SESSION-B") is a registry Run key — a classic persistence mechanism. Its `artifact_subtype` is `registry_key` and the artifact path points to `/cases/IR-2024-0301-WS07/registry/jsmith/NTUSER.DAT`. It is currently **ACTIVE** at confidence 0.8 but not yet CONFIRMED (it lacks an alternative-hypothesis bundle and corroboration).

The only other finding, **F-002**, is a Prefetch execution record for `RCLONE.EXE` (recorded by "SESSION-A") — that is evidence of execution, not persistence.

**Caveat:** Both findings were added via `state.add_finding` with auto-generated execution IDs (no underlying tool extraction audit trail), and neither session recorded its analysis lane as complete. So the persistence picture may be incomplete — the Run key extraction tools (`extract_registry_run_keys`) have not been run through this server's audit log for this case.
