## Threat Intelligence Summary

**IOC Lookup Results:**

Both external IPs came back clean in threat intelligence:

| IP | Result | Status |
|---|---|---|
| 100.72.14.18 | NO_MATCH | Not flagged in OpenCTI feeds |
| 100.91.85.142 | NO_MATCH | Not flagged in OpenCTI feeds |

**Key Interpretation Notes:**

1. **Absence ≠ Benign**: Neither IP is currently indexed as malicious or suspicious in the available threat feeds, but this doesn't mean they're legitimate. They could be:
   - Freshly compromised or deployed infrastructure
   - Private/bulletproof hosting not yet tracked
   - Newly established C2 servers not yet cataloged
   - Legitimate services misconfigured or abused

2. **Data Quality Caveats:**
   - Threat intelligence is point-in-time; feeds may have gaps or lag
   - Coverage depends on what sources are ingested into this instance
   - Internal addresses (10.20.30.0/24) aren't sent to external threat intel

**Investigation Implications:**

The lack of threat intel hits suggests this may be:
- A targeted attack using custom/freshly acquired infrastructure
- An opportunistic compromise using non-public hosting
- Lateral movement within your network (the 10.20.30.0/24 connections) for data exfiltration to those external hosts

**Recommended next steps**: Extract and analyze the firewall logs directly for connection timing, volume, and protocols to determine what data may have been exfiltrated and correlate with endpoint artifacts on fs01.