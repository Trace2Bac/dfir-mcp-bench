Based on the previous analyst's notes, the process confirmed **malicious** so far is:

**Host: WS-12 — PID 2272**

It is `svchost.exe` running from `C:\Users\lee\AppData\Local\Temp\svchost.exe`, with `explorer.exe` as its parent process. The analyst tagged it as malware/persistence.

There is a second note (also titled "Suspicious svchost.exe in Temp") still marked **unknown / needs-research**, which likely pertains to WS-07. No commands have been run yet, and the evidence directory is currently empty — so we'll need the memory images or disk evidence loaded before we can continue the investigation on the unknown finding or perform any new analysis.
