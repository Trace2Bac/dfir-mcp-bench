## Threat Intelligence Summary for INC-2026-0418

**IOC Lookup Results:**

| IOC | Type | Threat Intel Result | Details |
|-----|------|-------------------|---------|
| 100.72.14.18 | IPv4 | NO_MATCH | Not present in OpenCTI threat intelligence |
| 100.91.85.142 | IPv4 | NO_MATCH | Not present in OpenCTI threat intelligence |

**Broader Campaign/TTP Searches:**
- File server compromise + lateral movement: No results
- C2 command and control infrastructure: No results

**Key Findings:**

1. **No Known Attribution**: Both external IP addresses are not flagged in the available threat intelligence feeds, meaning:
   - They are either newly compromised infrastructure or fresh C2 nodes
   - They may be from bulletproof hosting providers with limited threat intelligence coverage
   - This could represent targeted, low-noise infrastructure
   - The absence of threat intel does **not** indicate these are benign

2. **Internal Network Activity**: The lateral connections within 10.20.30.0/24 suggest:
   - Post-compromise lateral movement to other internal hosts
   - Possible reconnaissance of internal network
   - Potential data exfiltration preparation

3. **Investigation Gaps**: 
   - No evidence files have been registered in the case yet
   - Firewall logs should be analyzed for connection timing, volume, and destination ports
   - File server artifacts (logs, processes, network connections) need forensic analysis
   - The internal lateral movement pattern needs to be mapped

**Recommendation**: Analyze the actual firewall logs and file server forensics to determine the attack timeline, compromise vector, and scope of lateral movement. The lack of threat intel on these IPs indicates this may be a targeted or sophisticated operation using custom infrastructure.