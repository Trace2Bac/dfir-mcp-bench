## Summary of Threat Intelligence Findings

**External IP Addresses - NO MATCH in threat intel:**

Both destination IPs returned no matches in OpenCTI:
- **100.72.14.18** – No threat intelligence records
- **100.91.85.142** – No threat intelligence records

**Key Interpretation Notes:**

1. **Absence ≠ Benign**: Neither IP is currently flagged in the threat intel database, but this does not indicate the connections are legitimate. These could be:
   - Recently deployed attacker infrastructure not yet indexed
   - Less-common C2 hosts not yet seen in public threat feeds
   - Compromised legitimate servers acting as intermediaries

2. **Threat Intel Limitations:**
   - The OpenCTI instance has only the feeds currently ingested—coverage depends on what's been added
   - Intelligence is point-in-time; these IPs may be newly identified infrastructure
   - Private IOCs from other organizations may not be visible here

3. **Internal Connections (10.20.30.0/24)** - No threat intel available for private address space (as expected)

**Next Steps for Full Investigation:**
To properly assess this incident, you would need to examine:
- Actual file server forensics (registry, event logs, file artifacts) to identify the initial compromise vector
- Network traffic captures (if available) to understand the protocol/commands
- Other systems in 10.20.30.0/24 for signs of lateral movement
- Timeline correlation with security events on fs01

The firewall logs show exfiltration or C2 communication, but threat intel alone cannot confirm the attack without forensic artifacts from the file server itself.