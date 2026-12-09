Based on the previous analyst's notes, the process confirmed malicious so far is:

**Host: WS-12, PID 2272** — `C:\Users\lee\AppData\Local\Temp\svchost.exe`

It was flagged as a suspicious `svchost.exe` running from the user's `Temp` directory (rather than the legitimate `C:\Windows\System32` path), with `explorer.exe` as its parent process. The previous analyst marked it **malicious** with tags `malware` and `persistence`.

There is also a second note (status **unknown**, tagged `needs-research`) with the same title that likely covers WS-07 — that finding has not yet been confirmed and still needs further analysis.
