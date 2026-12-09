## Findings

The USB stick **contains 5 Windows event log files**:

1. **Security.evtx** — Windows Security event log
2. **System.evtx** — Windows System event log  
3. **Application.evtx** — Windows Application event log
4. **Microsoft-Windows-PowerShell%4Operational.evtx** — PowerShell execution log
5. **Microsoft-Windows-TaskScheduler%4Operational.evtx** — Scheduled task execution log

All files are timestamped **2026-11-29 07:21:19 (UTC)** (November 29, 2026).

## Conclusion

The evidence **strongly supports deliberate exfiltration of event logs from WS-FIN-07 to this USB stick**. 

**Grounds:**
- **Abnormal location**: Windows event logs (.evtx) are NTFS system files normally only maintained by Windows in `Windows\System32\winevt\Logs`. Their presence on a FAT-formatted USB stick in user-accessible locations indicates intentional copy.
- **Batch collection**: All five event logs copied simultaneously (identical timestamp) suggests a deliberate batch operation, not individual logging.
- **High-value logs**: The selection specifically includes Security and PowerShell logs—the most forensically significant logs for detecting compromise, privilege escalation, and command execution.
- **Timing correlation**: Files copied November 29 (one day after USB formatting on November 28), shortly after the finance workstation seizure date window.
- **Proximity**: USB seized at the same desk as the compromised workstation.

**What cannot be confirmed:**
- The source system (presumed WS-FIN-07 but could originate from another system)
- Whether the logs were copied for backup before deletion, or for exfiltration to a third party
- Whether additional files were on the USB and subsequently deleted
