## WS07 Findings Count

WS07 (case **IR-2024-0301-WS07**) has **3 findings** total.

## FS01 Activity Burst

Yes, file server FS01 (case **IR-2024-0301-FS01**) shows a significant burst of related activity:

- **Time window:** 2024-03-01 11:02:13 – 11:03:30 UTC (77-second window)
- **Sources:** 3 distinct artifact types
  - EVTX (Windows Event Log)
  - Prefetch (execution history)
  - SRUM (System Resource Utilization Monitor)
- **Confidence:** 0.9

This tight temporal cluster (3 events across 3 sources within 77 seconds) indicates coordinated activity during the suspected data exfiltration window. The multi-source corroboration strengthens the confidence in this activity burst.
