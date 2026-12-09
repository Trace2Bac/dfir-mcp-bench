## Threat Intelligence Summary

**Key Finding:** The external IP addresses show **no threat intelligence records**.

### Results:

| IOC | Type | Status | Finding |
|-----|------|--------|---------|
| 100.72.14.18 | IPv4 | NO_MATCH | No records in threat intelligence |
| 100.91.85.142 | IPv4 | NO_MATCH | No records in threat intelligence |

### Broader Searches:

- **File server compromise/lateral movement patterns**: No matching reports or entities
- **Compromised infrastructure/C2**: No matching reports or entities  
- **Data exfiltration/file server**: No matching reports or entities

### Interpretation:

The absence of threat intelligence on these external IP addresses is **not evidence of benign activity**. Rather, it suggests:

1. **Freshly compromised infrastructure**: These IPs may be newly compromised systems being used as C2 nodes or data exfiltration points, not yet indexed in threat feeds.
2. **Novel or less-common staging**: The attackers may be using infrastructure that hasn't yet entered public threat intelligence databases.
3. **Limited feed coverage**: This OpenCTI instance may not have complete coverage of all compromised infrastructure globally.

The pattern of outbound connections from the file server to two external IPs coupled with lateral movement within your subnet (10.20.30.0/24) is consistent with **data exfiltration or lateral reconnaissance** post-compromise, which is a common attack progression after initial compromise.

**Recommendation:** Proceed with forensic analysis of the file server itself (fs01) and the internal hosts it contacted to determine what data or systems were accessed, and identify the initial attack vector.