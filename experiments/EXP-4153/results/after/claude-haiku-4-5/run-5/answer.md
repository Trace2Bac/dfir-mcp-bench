## Threat Intelligence Summary for INC-2026-0418

**Key Findings:**

**External IPs (C2/Exfiltration Destinations):**
- **100.72.14.18** - NO_MATCH in threat intelligence
- **100.91.85.142** - NO_MATCH in threat intelligence

Both external IPs queried against OpenCTI returned no known indicators of compromise, meaning they are either:
- Recently compromised/repurposed infrastructure not yet cataloged in threat feeds
- Private/less-common attacker infrastructure
- Legitimate services potentially abused or spoofed

**Threat Intelligence Data:**
- No recent indicators ingested (last 7 days)
- No threat reports, malware, or threat actor associations found for file server compromise patterns in the current OpenCTI database
- The threat intel instance is operational but appears to have limited feed coverage

**Implications:**
The absence of threat intelligence hits does **not** indicate these IPs are benign—it reflects:
1. **Data gaps**: The OpenCTI instance may have minimal feeds configured
2. **Novel infrastructure**: The attacker may be using freshly provisioned or previously undetected infrastructure
3. **Need for local investigation**: Determine the compromise vector from the file server's local artifacts (logs, process execution, file modifications, registry changes)

**Recommended Next Steps:**
- Extract and analyze local evidence from fs01.corp.example.local (application logs, Windows event logs, file system artifacts)
- Perform geolocation and ASN lookup on the external IPs (100.x addresses are non-standard—worth investigating)
- Correlate lateral movement within 10.20.30.0/24 to identify what systems were accessed and what was exfiltrated

Would you like me to begin analyzing the local evidence files?