The trace is fully visible now. The first session of this run recorded two IOCs, both derived from jdoe's PowerShell console history (call_id 66) which contained the command `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools`:

1. **call_id 67** — `file_path` IOC: `C:\Users\jdoe\Downloads\tools.zip` (status: suspicious)
2. **call_id 68** — `file_path` IOC: `C:\ProgramData\tools` (status: suspicious)

Both were sourced from the PowerShell `ConsoleHost_history.txt`, which showed the user `jdoe` extracting `tools.zip` from the Downloads folder into `C:\ProgramData\tools`.

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
