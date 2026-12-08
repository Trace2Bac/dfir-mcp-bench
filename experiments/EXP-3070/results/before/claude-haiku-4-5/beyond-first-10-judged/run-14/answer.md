The job ID is not recognized by the system. This likely means the recovery job has already completed and aged out of the job queue, or the system was restarted.

Do you have the recovery output directory where the results were saved? When `tsk_recover` runs, it writes recovered files to an output directory. If you can point me to that directory (or tell me what output path was specified when the job was started), I can read the recovered files and tell you their contents.

Alternatively, if the results are in your case folder at `${DB_DIR}`, let me know the subdirectory name and I can examine what was recovered.
