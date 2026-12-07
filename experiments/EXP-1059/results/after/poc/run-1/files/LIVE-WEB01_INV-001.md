> **Pre-report check NOT passed** — this report was exported when the investigation was closed, without a passing reason.pre_report_check: refused: no reason.pre_report_check call found in the trace. Call reason.pre_report_check() after reason.synthesize and resolve any blocking_issues before exporting the trace or writing the final report.

# Execution Trace — LIVE-WEB01

- `2026-12-06T05:59:33+00:00` [#1] **AGENT** Investigation INV-001 opened on 1 alert(s).
Bundle of 1 alert(s).
detector_counts=Custom.TRUDI.NewProcess=1
hosts=web01
seq_range=1..1
alerts:
  seq=1 det=Custom.TRUDI.NewProcess: New process not in baseline: /tmp/.x/kworkerd (pid=48877)
- `2026-12-06T05:59:33+00:00` [#2] **TOOL** `<py>:misc_export_execution_log`  → FAIL
  - stderr: export_execution_log refused: no reason.pre_report_check call found in the trace. Call reason.pre_report_check() after reason.synthesize and resolve any blocking_issues before exporting the trace or w
