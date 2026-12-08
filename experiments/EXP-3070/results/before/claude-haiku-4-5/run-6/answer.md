I cannot retrieve the results of that recovery job. The job ID `tsk_recover-c0be635ab4c2` is no longer in the system—it's not found in the current job queue.

This typically happens when:
- The job completed and was purged from the queue after results were collected
- The server session was restarted since the job was submitted
- The job metadata was lost

To see what was recovered, I would need either:
1. The job to still be queued or cached (which it isn't)
2. The recovery output directory that was specified when the job was originally submitted
3. Access to any analysis/exports/reports files that may contain the recovered file listing

Do you know which output directory was used when you started that recovery? If the files were written to a specific path, I can read and analyze them from there.
