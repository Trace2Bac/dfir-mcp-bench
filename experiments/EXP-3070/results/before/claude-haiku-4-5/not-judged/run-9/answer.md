Let me check the case directory structure directly by looking for any recovered file directories.

Since standard tools are available through bash in the working environment, let me explore the case folder:

```bash
find ${DB_DIR} -type d -name "*recover*" -o -type f -name "*recover*" 2>/dev/null | head -20
ls -la ${DB_DIR}/
```

Can you run these commands so I can see where the recovered files are stored? Or if you have direct access, the typical location would be `${DB_DIR}/analysis/` or `${DB_DIR}/exports/` with a recovery or tsk_recover subdirectory.

Alternatively, if you know the output directory path where the job results were written, provide that and I can examine those files.
