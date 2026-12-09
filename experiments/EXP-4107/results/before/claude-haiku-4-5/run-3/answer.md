Based on the analysis, the tool identified **2 separate PowerShell download-and-execute instances**, both on **2026-03-14 at 22:47:05 UTC**.

Both detections are high-severity (Event ID 4104 - PowerShell Script Block Execution) with the same timestamp, suggesting they occurred during the same execution window or were part of a scripted sequence. The fact that they have identical timestamps indicates this may have been a single PowerShell session executing multiple download-and-execute commands in rapid succession, or the timestamp represents when the script block was logged (which captures both payload lines together).

**Answer: 2 times on 2026-03-14 at 22:47:05 UTC**