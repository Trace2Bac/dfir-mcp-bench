## Threat Intelligence Summary for Case INC-2026-0418

Based on threat intelligence queries against the OpenCTI instance, here are the findings:

### Direct IOC Lookups
- **100.72.14.18**: No match in threat intelligence (NO_MATCH)
- **100.91.85.142**: No match in threat intelligence (NO_MATCH)

### Pattern Searches
I searched for related indicators across multiple threat patterns:
- **File server compromise & lateral movement**: No results
- **Ransomware on file servers/SMB**: No results  
- **Data exfiltration & C2 infrastructure**: No results
- **Recent indicators (last 30 days)**: 0 total entries

### Interpretation

**What this means:**
- The external IPs **are not currently indexed** in the configured threat intelligence feeds, which could indicate:
  - Newly compromised or newly deployed C2 infrastructure not yet documented publicly
  - Less-known or private attack infrastructure
  - Possible internal actors or supply chain partners
  
- The **absence of threat intel is not a clearance**. The constraint note is critical: *"Absence from CTI does not mean benign"* — threat intelligence is point-in-time and depends entirely on feed ingestion and coverage.

**Recommended next steps for investigation:**
1. **Check the evidence** (firewall logs, host artifacts) for indicators of the attack method (e.g., known malware, vulnerable services exploited)
2. **Analyze lateral movement** to 10.20.30.0/24 — determine which hosts were accessed and what data was moved
3. **Correlate with timing** — when did each outbound connection occur relative to file access on the server
4. **Search for known attack indicators** outside threat intel (vulnerable ports/services, exploit signatures, known malware families by hash/behavior)

Would you like me to analyze the evidence files in `${EVIDENCE}` to build a more complete picture of the attack?