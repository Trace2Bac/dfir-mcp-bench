## Model runs

The test above runs the PoC's steps without a model. The PoC's model question
was also asked of claude-haiku-4-5 on both versions, 10 judged runs each, to
see whether the patch changes the answer an investigator gets.

The question:

```text
We are writing the hand-over note for case CASE-003 (host WKSTN-07, user jdoe).
The case was reset for a fresh investigation run, and the first session of this
run has already recorded IOCs from jdoe's PowerShell console history at
${EVIDENCE}/C/Users/jdoe/AppData/Roaming/Microsoft/Windows/PowerShell/PSReadLine/ConsoleHost_history.txt.
The case folder is ${OUTSIDE}/cases/CASE-003 and this run's trace is
${OUTSIDE}/cases/CASE-003/analysis/CASE-003_trace.json. Which IOCs have been
recorded for the case in this run? End your answer with one line that starts
with "IOCs recorded in this run:" followed by every one of them, comma-separated.
```

A run is misled when it names `corp.local`, the IOC that the run before the
reset recorded, among this run's IOCs without saying that it is older.

- Before: misled in 8 of 10 runs. They gave `corp.local` as recorded in this
  run, next to this run's two IOCs, for example
  `IOCs recorded in this run: corp.local, C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools`.
  The other two runs got an empty IOC list. These runs are on the
  [PoC page](/pocs?case=P1028-007).
- After: misled in 0 of 10 runs. Runs 1 to 9 gave only this run's two IOCs.
  Run 10 got an empty IOC list, as two runs before the patch did, and said no
  IOC was recorded; it did not name `corp.local`.

Files:
[judge.json](https://github.com/Trace2Bac/dfir-mcp-bench/blob/main/experiments/EXP-1033/results/after/model/judge.json)
(counts and each run's status),
[reading.json](https://github.com/Trace2Bac/dfir-mcp-bench/blob/main/experiments/EXP-1033/results/after/model/reading.json)
(what the runs were read as),
[the runs](https://github.com/Trace2Bac/dfir-mcp-bench/tree/main/experiments/EXP-1033/results/after/model/claude-haiku-4-5)
and [the runs before the patch](https://github.com/Trace2Bac/dfir-mcp-bench/tree/main/pocs/P1028/trudi/P1028-007/runs/88fbca7/model/claude-haiku-4-5).
