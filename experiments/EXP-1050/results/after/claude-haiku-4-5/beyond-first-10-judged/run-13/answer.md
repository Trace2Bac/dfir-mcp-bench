I'm encountering a state isolation issue. The savvydfir-mcp server has locked the state to WS07, and when I attempt to access FS01, it rejects the case switch because they maintain separate state files but only one can be active at a time.

**For WS07: 3 findings**

**For FS01:** I cannot currently access this case because the state manager is enforcing single-case isolation. 

Could you clarify:
1. Has the FS01 case (IR-2024-0301-FS01) been formally initialized/opened from the manifest, or does it need to be?
2. Do you need me to work on FS01 in a separate session, or is there a way to switch case contexts in your setup?

The findings indicate WS07 had suspicious activity (Rclone execution from Public\Documents on 2024-03-01), which aligns with the data exfiltration concern.
