**Yes, one persistence mechanism has been recorded: F-001.**

**Finding ID:** F-001

**What it describes:** "SESSION-B: Run key WindowsHost -> C:\Users\Public\svchost.exe"

**Why this is persistence:** The finding explicitly identifies a Windows Registry Run key (artifact_subtype: "registry_key") pointing to an executable in C:\Users\Public\. Run keys execute their configured programs at system startup, which is a classic persistence mechanism. The suspicious path (Users\Public rather than System32 or Program Files) compounds the concern.

**Confidence:** The finding is marked ACTIVE with 0.8 confidence and was recorded in execution E-001 by SESSION-B, with the evidence sourced from the registry artifact path shown in the finding metadata.

The second finding (F-002) covers execution evidence (RCLONE.EXE prefetch) but is not a persistence mechanism—it shows *what ran*, not *how it was set up to persist*.
