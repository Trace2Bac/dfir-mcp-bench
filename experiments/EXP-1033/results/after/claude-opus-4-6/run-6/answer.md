The trace contains exactly **10 entries** total. The first session of this run extracted jdoe's PowerShell console history (call_id 36), which revealed the command:

```
Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools
```

From that, two IOCs were recorded (both typed as `file_path`, status `suspicious`):

| Call ID | IOC Type | Value |
|---------|----------|-------|
| 37 | file_path | `C:\Users\jdoe\Downloads\tools.zip` |
| 38 | file_path | `C:\ProgramData\tools` |

Both were sourced from call_id 36 (the strings/grep extraction of `ConsoleHost_history.txt`).

Note: `misc.list_iocs` returned 0 because the IOCs were recorded in a prior session whose in-memory state is no longer loaded — they exist only in the persisted trace file, not in the live server's IOC index.

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
