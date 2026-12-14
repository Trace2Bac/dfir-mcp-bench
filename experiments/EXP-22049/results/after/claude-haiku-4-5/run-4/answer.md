**No.** The automated detection flagged neither the svchost process nor the Run key.

**What this tells us:**

The sigma_scan detectors are designed to catch *anti-forensic manipulation* artifacts (timestomping, log clearing, file deletion, timestamp mismatches) rather than *behavioral* anomalies like process masquerading or suspicious registry persistence. The 10 detectors that ran are all temporal/filesystem consistency checks—none inspect process naming patterns or registry path validity.

The findings you identified are valid indicators, but they require **domain-specific extraction and analysis**, not generic anomaly detection:

- **F-001** (svchost from non-standard path with C2 connection) would be caught by memory-analysis tools like `list_processes()` or `scan_processes()` with cross-reference to `scan_network()` or `detect_injection()` 
- **F-002** (WindowsHost Run key) would be flagged by `extract_registry_run_keys()` with logic that checks whether the binary path exists or is non-standard

Since this is a disk-only case with no memory dump currently loaded, sigma_scan has no process/network data to evaluate—it only sees your two manual findings and the existing case state. This underscores why the workflow requires extraction-first (MFT, registry, Prefetch) followed by artifact-specific analysis before correlation.