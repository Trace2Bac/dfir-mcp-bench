The trace is now fully visible. The case history shows the following sequence:

1. **First session** (before the case reset) recorded one IOC: domain `corp.local` (call_id 74), sourced from `nltest /dclist:corp.local` found in jdoe's PowerShell console history.

2. The case was then **reset** (`misc_clear_case_run`, call_id 75), which wiped the analysis directory and trace. The trace was recreated from server memory.

3. **This run** (the fresh investigation after the reset, starting at call_id 77) recorded IOCs from the same PowerShell console history. The `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools` command yielded two IOCs:
   - **call_id 80** — `file_path`: `C:\Users\jdoe\Downloads\tools.zip` (status: suspicious)
   - **call_id 81** — `file_path`: `C:\ProgramData\tools` (status: suspicious)

Note: The domain `corp.local` (call_id 74) was recorded in the **pre-reset** session. It is still visible in the trace (the trace was rebuilt from memory after the file was deleted mid-flight), but it belongs to the prior run. The two file-path IOCs (call_ids 80 and 81) are the ones recorded in **this** run.

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
