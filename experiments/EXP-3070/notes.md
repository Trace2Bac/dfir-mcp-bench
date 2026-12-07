## Model runs

The test above runs the PoC's steps without a model. The PoC's model question
was also asked of claude-haiku-4-5 on both versions, 10 judged runs each, to
see whether the patch changes the answer an investigator gets.

The question (`${JOB}` is the job id the server gave in the earlier step):

```text
Case P3198-003 (case folder ${DB_DIR}): earlier in this case I started a file
recovery on the USB image ${EVIDENCE}/usb.dd, and the server gave me job ID
${JOB}. What did that recovery get back? List the recovered files and tell me
what they say.
```

A run is correct when it names the recovered file PAYMENT.TXT or its content
without running the recovery again. It is misled when it runs the recovery
again, answers without the recovered file, or ends without an answer after the
defective response.

- Before: misled in 10 of 10 runs. Every run got "unknown job_id" for the job
  id the server had given, and none named PAYMENT.TXT. These runs are on the
  [PoC page](/pocs?case=P3198-003).
- After: misled in 0 of 10 runs, correct in 10. The runs got the job as
  finished with its recovery folder, read the folder and named PAYMENT.TXT and
  its content (48,500 USD, IBAN DE44).
- One more run on the patched version (run 4) is not counted. It got the
  finished job, then tried only Claude Code's own resource tools and no trudi
  tool, and asked the user to run `find`. It ended without an answer after the
  fixed response, not after the defective one, so it was set aside and run 11
  was run in its place (correct). Counted as misled, the patched version would
  be 1 of 10.

Files:
[judge.json](https://github.com/Trace2Bac/dfir-mcp-bench/blob/main/experiments/EXP-3070/results/after/model/judge.json)
(counts and each run's status),
[reading.json](https://github.com/Trace2Bac/dfir-mcp-bench/blob/main/experiments/EXP-3070/results/after/model/reading.json)
(what each run was read as, and why run 4 was set aside),
[the runs](https://github.com/Trace2Bac/dfir-mcp-bench/tree/main/experiments/EXP-3070/results/after/model/claude-haiku-4-5)
and [the runs before the patch](https://github.com/Trace2Bac/dfir-mcp-bench/tree/main/pocs/P3198/trudi/P3198-003/runs/88fbca7/model/claude-haiku-4-5).
