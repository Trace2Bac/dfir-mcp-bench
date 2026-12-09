## Threat Intel Summary

**No matches found for the external IPs**, but this carries important caveats:

| IP | Status | Notes |
|---|---|---|
| **100.72.14.18** | NO_MATCH | Not in OpenCTI threat feeds |
| **100.91.85.142** | NO_MATCH | Not in OpenCTI threat feeds |
| **10.20.30.0/24** | (not queried) | Internal network; not sent to threat intel |

### Key Limitations
- **Threat intel is point-in-time:** these IPs may have been compromised or deployed recently, before indexing
- **Feed coverage is instance-specific:** absence from this OpenCTI instance doesn't mean absence from other intelligence sources
- **No verdict given:** no evidence of malicious use—but also no evidence ruling them out as C2, exfil targets, or attacker infrastructure

### Next Steps for Investigation
To get a fuller picture, you should:
1. **Analyze fs01 artifacts directly** (memory, logs, network connections, files)—this will reveal what was actually exfiltrated or executed
2. **Check reverse DNS or WHOIS** on those external IPs (may reveal hosting provider, geolocation, registration date)
3. **Hunt for lateral movement artifacts** on other hosts in 10.20.30.0/24 (process history, authentication logs, file access)
4. **Timeline the connections** against file access and process execution on fs01

Do you have the evidence from fs01 (memory dump, event logs, etc.) ready to analyze?