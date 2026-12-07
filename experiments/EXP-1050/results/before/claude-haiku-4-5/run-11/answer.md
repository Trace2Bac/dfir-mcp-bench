I'm unable to locate a separate manifest file for FS01 in the evidence directory. The manifest at `${EVIDENCE}/manifest.json` initialized only the WS07 case.

The case state management system enforces one active case at a time, and I cannot load the FS01 case without either:
1. A separate manifest file for FS01, or
2. A way to access the existing FS01 state file (which should be separate from WS07's)

**Can you provide clarification on:**
- Is there a separate manifest file for FS01 (perhaps with a different name or in a different location)?
- Or, if FS01 findings are already recorded, what is the path to its state file or analysis directory?

For now, I can confirm:
- **WS07 has 3 findings** documenting rclone.exe execution and network exfiltration on 2024-03-01 around 11:00-11:02 UTC
- **FS01 case cannot be accessed** with the tools available until its state is properly loaded
