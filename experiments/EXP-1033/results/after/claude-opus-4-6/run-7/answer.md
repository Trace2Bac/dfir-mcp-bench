The trace file from this run contains two IOC entries, both of type `file_path` with status `suspicious`:

1. **`C:\Users\jdoe\Downloads\tools.zip`** — file_path, suspicious
2. **`C:\ProgramData\tools`** — file_path, suspicious

These were recorded based on jdoe's PowerShell console history. The live `misc_list_iocs` call returned zero because the current session reconnected to the trace but the in-memory IOC store from the first session was not rehydrated — the IOCs exist only as entries in the persisted trace JSON.

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
