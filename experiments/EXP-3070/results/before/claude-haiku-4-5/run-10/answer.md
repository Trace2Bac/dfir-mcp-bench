I cannot locate the recovery job record—it's been purged from the queue. To find the recovered files, I need to know where the output directory was specified when the recovery was run. 

Could you provide the output directory path where the files were recovered to? It would typically be under:
- `${DB_DIR}/analysis/recovery/` or
- `${DB_DIR}/exports/recovery/` or similar

Alternatively, do you remember the full command or output directory path that was used with that `tsk_recover` job?
