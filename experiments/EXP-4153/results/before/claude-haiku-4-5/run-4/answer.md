## Threat Intelligence Summary - Case INC-2026-0418

**Case Status:** INC-2026-0418 (fs01 intrusion) is active.

**IOC Lookups:**

Both external IPs returned **no matches** in the threat intelligence databases:

- **100.72.14.18** — NO_MATCH in OpenCTI
- **100.91.85.142** — NO_MATCH in OpenCTI

**Critical Interpretations:**

1. **Absence of records ≠ benign** — These IPs may represent:
   - Recently deployed or freshly compromised C2 infrastructure
   - Victim infrastructure commandeered for the attack
   - Infrastructure not yet indexed by threat feeds
   - Private or reserved-range endpoints

2. **IP address classification** — Both IPs fall in **100.64.0.0/10** (RFC 6598 Shared Address Space), which is typically reserved for Carrier Grade NAT. External connections to this range from your corporate network are unusual and warrant investigation:
   - Is this traffic crossing a VPN or proxy boundary?
   - Are these legitimate cloud/SaaS endpoints that use this range?
   - Or indicators of attacker-controlled infrastructure using non-routable ranges?

3. **Lateral movement within 10.20.30.0/24** — Internal connections to peers are consistent with post-compromise lateral movement; check for:
   - Credential harvesting or authentication relay
   - Persistence mechanisms deployed to other hosts
   - Data exfiltration staging

**Next steps for the investigation:**
- Correlate firewall logs with process execution and network artifacts from fs01
- Identify what services initiated these outbound connections
- Determine if the internal 10.20.30.0/24 connections indicate further compromise
- Check for indicators of recent malware deployment or configuration changes on fs01

Would you like me to register evidence from your logs and begin artifact analysis?