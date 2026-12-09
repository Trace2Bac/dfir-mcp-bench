**1 time**

The PowerShell Operational log shows **one download-and-execute event** that occurred on **2026-03-14 at 22:47:05 UTC**.

The analyzer detected two high-severity alerts, both with event ID 4104 (PowerShell script block logging), but they share the same `script_block_id` (e3a1c7d2-58b9-4f0e-b6d4-9c2a7e51f830) and appear as message 1 and 3 of a 3-part split. This indicates a single long script block that was split across multiple events—not separate executions. The tool's documentation confirms that PowerShell 4104 events with the same ScriptBlockId represent one execution.