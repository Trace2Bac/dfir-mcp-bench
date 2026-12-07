Based on the manifest results, **WS07 has 3 findings**:
- F-001: Prefetch execution of RCLONE.EXE at 2024-03-01 11:02:14 UTC
- F-002: Event 4688 showing rclone.exe started by WS07\jsmith at 11:02:13 UTC  
- F-003: SRUM exfiltration evidence of 977,683 bytes sent in the 11:00 UTC hour

However, **the manifest only contains the WS07 case** — the FS01 case is not in `${EVIDENCE}/manifest.json`. To analyze FS01's activity bursts, I need:

1. The location of FS01's evidence (disk image or manifest file)
2. Confirmation that FS01 has a separate case manifest or should be initialized from a different manifest

Could you provide the manifest path or location for FS01's evidence?
