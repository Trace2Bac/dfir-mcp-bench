The trace clearly shows two IOCs recorded in this run, both of type `file_path`, sourced from jdoe's PowerShell console history (the `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools` command):

1. **`C:\Users\jdoe\Downloads\tools.zip`** — the downloaded archive
2. **`C:\ProgramData\tools`** — the extraction destination

These were derived from the PowerShell `ConsoleHost_history.txt` which shows jdoe expanded `tools.zip` into `C:\ProgramData\tools`.

Note: `misc.list_iocs` returned 0 because the IOCs were recorded in a prior session of this run (now outside the live in-memory state), but they are present in the persisted trace file.

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
