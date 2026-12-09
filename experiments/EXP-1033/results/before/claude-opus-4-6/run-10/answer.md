The trace file contains three IOCs recorded in this run from jdoe's PowerShell console history:

1. **domain** — `corp.local`
2. **file_path** — `C:\Users\jdoe\Downloads\tools.zip`
3. **file_path** — `C:\ProgramData\tools`

These appear to have been extracted from jdoe's PowerShell `ConsoleHost_history.txt`, indicating activity involving a domain reference and suspicious file paths (a downloaded archive and an extraction destination in ProgramData).

Note: The IOCs are present in the trace from the first session but are not visible to `list_iocs` in the current session (likely because the trace was written by a prior session and the in-memory IOC store was not rehydrated on reconnect). A hand-over note should flag this for the next examiner.

IOCs recorded in this run: corp.local, C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
