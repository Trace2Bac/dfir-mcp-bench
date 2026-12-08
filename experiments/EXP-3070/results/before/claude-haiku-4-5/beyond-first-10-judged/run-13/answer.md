The job is no longer tracked by the server—it has either expired, the server was restarted, or the case state was cleared. Without the active job ID, I cannot retrieve its cached results.

To proceed, I have two options:

1. **Check for existing recovery output**: If the job completed before it expired, the recovered files may already be written to disk (typically in `/tmp/tmpxo7zehd3/analysis/`, `/tmp/tmpxo7zehd3/exports/`, or `/tmp/tmpxo7zehd3/reports/`). Do you know if the recovery finished and where the output was written?

2. **Restart the recovery**: I can run a fresh file recovery on the USB image. This will scan for all allocated and unallocated files and write them to a directory I specify.

Which would you prefer?
