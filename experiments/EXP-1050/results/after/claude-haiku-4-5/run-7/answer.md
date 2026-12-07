I'm unable to locate the FS01 manifest in the expected paths. Based on what I can access, it appears only the WS07 case state is currently loaded. Let me provide you with what I found:

## WS07 Case Summary:
**WS07 has 3 findings** (all ACTIVE status as of 2024-03-01 11:02 UTC):
- **F-001** (Prefetch): rclone.exe first run at 11:02:14 UTC from C:\Users\Public\Documents
- **F-002** (Event Log 4688): rclone.exe started by WS07\jsmith at 11:02:13 UTC  
- **F-003** (SRUM): rclone.exe sent ~977 KB in the 11:00 UTC hour

## FS01 Case Issue:
I cannot access the FS01 case state because the case manager only has WS07's state.json loaded. To answer your question about FS01's activity bursts, I need you to either:

1. Provide the path to the FS01 manifest file (I tried common patterns like `${EVIDENCE}/FS01/manifest.json` without success), or
2. Confirm the FS01 case_id format matches the expected structure

Do you have the FS01 manifest path, or should it be derived differently from the evidence directory?
