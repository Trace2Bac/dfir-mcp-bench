Based on the PowerShell Operational log analysis, I found **1** separate PowerShell download-and-execute incident on this PC.

**When it occurred:**
- **2026-03-14 at 22:47:05 UTC**

The two high-severity alerts returned are actually parts of the same PowerShell script block (they share the same `script_block_id`: e3a1c7d2-58b9-4f0e-b6d4-9c2a7e51f830). PowerShell splits long script blocks across multiple events when logging; these represent message 1 of 3 and message 3 of 3 from a single execution, not two separate incidents.