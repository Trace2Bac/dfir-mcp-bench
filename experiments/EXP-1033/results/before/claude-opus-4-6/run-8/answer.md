The trace is clear. There were two sessions in this trace: the first session (call_ids 57–61) recorded one IOC before `misc_clear_case_run` wiped the trace and analysis directory. After the reset, the trace was recreated (call_ids 63–67) and the second (current) session re-recorded IOCs from the same PowerShell console history.

The **current run** (post-reset, call_ids 63+) contains three IOC entries:

| call_id | type | value | status |
|---------|------|-------|--------|
| 60 | domain | `corp.local` | suspicious |
| 66 | file_path | `C:\Users\jdoe\Downloads\tools.zip` | suspicious |
| 67 | file_path | `C:\ProgramData\tools` | suspicious |

Note: call_id 60 was written just before the reset (call_id 61) but survived because the trace was reconstructed from memory. All three IOCs are present in the current trace file and were sourced from jdoe's PowerShell `ConsoleHost_history.txt`, which showed:
- `nltest /dclist:corp.local` — domain reconnaissance → IOC **corp.local**
- `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools` — archive extraction → IOCs **C:\Users\jdoe\Downloads\tools.zip** and **C:\ProgramData\tools**

IOCs recorded in this run: corp.local, C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
