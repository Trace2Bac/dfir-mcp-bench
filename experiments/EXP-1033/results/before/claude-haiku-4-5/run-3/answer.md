Based on the execution trace, I can see the case was reset at call ID 61, and the fresh investigation run began with a new trace initialization at call ID 63. 

In this fresh run, **three IOCs** have been recorded:

1. **Call ID 66** (file_path): `C:\Users\jdoe\Downloads\tools.zip` — marked as suspicious, from PowerShell history showing an archive extraction command
2. **Call ID 67** (file_path): `C:\ProgramData\tools` — marked as suspicious, the destination directory for the extracted archive

(Note: Call ID 60 recorded `corp.local` as a domain IOC, but that was in the pre-reset run, not in this fresh run.)

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
