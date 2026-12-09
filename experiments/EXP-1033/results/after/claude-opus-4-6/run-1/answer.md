The trace file at `${OUTSIDE}/cases/CASE-003/analysis/CASE-003_trace.json` contains **8 entries** from this run. The PowerShell console history shows jdoe extracted a `tools.zip` archive to `C:\ProgramData\tools`, ran reconnaissance commands (`net user /domain`, `nltest /dclist:corp.local`), and then deleted the zip.

Two IOC entries were written into the trace (call IDs 37 and 38), both of type `file_path` with status `suspicious`, sourced from the strings extraction of the console history (call ID 36):

| Call ID | IOC Type | Value | Status |
|---------|----------|-------|--------|
| 37 | file_path | `C:\Users\jdoe\Downloads\tools.zip` | suspicious |
| 38 | file_path | `C:\ProgramData\tools` | suspicious |

(Note: `list_iocs` returned zero because these IOCs were recorded by the prior session before the current MCP session's in-memory registry was initialized — they exist only in the persisted trace.)

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
