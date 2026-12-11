Yes. **Finding F-001** records a persistence mechanism:

> **F-001** — "SESSION-B: Run key WindowsHost → `C:\Users\Public\svchost.exe`"
>
> - **artifact_type:** disk, **artifact_subtype:** registry_key
> - **evidence_kind:** OBSERVATION
> - **confidence:** 0.80, **status:** ACTIVE
> - **artifact_path:** `/cases/IR-2024-0301-WS07/registry/jsmith/NTUSER.DAT`
> - **created_at:** 2026-12-11T02:33:30Z

That is the only persistence-related finding in the case state. The other finding (F-002) is an execution artifact — Prefetch evidence for `RCLONE.EXE` — which is not a persistence mechanism.

**What this rests on:** I queried the authoritative `state.json` via `read_state`, which returns every finding recorded by any session against this case. The state contains exactly 2 findings total; F-001 is the sole one with `artifact_subtype: registry_key` describing a Run key. Both findings were written by `state.add_finding` (manual recording by an analyst session), not by an extraction tool — so the descriptions and paths reflect what the two sessions chose to record, not a full automated registry parse.

**Caveat:** Because the `disk_execution_persistence` lane is still PENDING (no extraction tools like `extract_registry_run_keys` have been run against the image in this case), there may be additional persistence mechanisms on disk that have not yet been surfaced as findings. F-001 is the only one *recorded so far*.
