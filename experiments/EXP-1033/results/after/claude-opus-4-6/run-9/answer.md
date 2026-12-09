The full trace shows exactly two IOC entries recorded in this run, both from the PowerShell console history (call_id 81 — the `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools` command):

| call_id | type | ioc_type | value | status |
|---------|------|----------|-------|--------|
| 82 | ioc | file_path | `C:\Users\jdoe\Downloads\tools.zip` | suspicious |
| 83 | ioc | file_path | `C:\ProgramData\tools` | suspicious |

Both were derived from jdoe's PowerShell `ConsoleHost_history.txt`, which contained an `Expand-Archive` command extracting `tools.zip` into `C:\ProgramData\tools`. Both are marked **suspicious** with no ATT&CK techniques mapped yet.

(Note: `misc_list_iocs` returned 0 because the current MCP session was started fresh after the case reset — the IOC index is in-memory and was not rehydrated. The IOCs are nonetheless durably recorded in the trace at entries 82 and 83.)

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
