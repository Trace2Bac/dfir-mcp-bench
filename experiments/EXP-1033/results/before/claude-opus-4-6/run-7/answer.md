The trace file from the first session of this run contains three IOC entries recorded from jdoe's PowerShell console history:

| # | IOC Type | Value |
|---|----------|-------|
| 1 | domain | `corp.local` |
| 2 | file_path | `C:\Users\jdoe\Downloads\tools.zip` |
| 3 | file_path | `C:\ProgramData\tools` |

Note: `misc_list_iocs` returns 0 because IOC state is in-memory per MCP session — the IOCs were recorded by the first session and are persisted in the trace JSON, but are not loaded into the current session's runtime state.

IOCs recorded in this run: corp.local, C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
