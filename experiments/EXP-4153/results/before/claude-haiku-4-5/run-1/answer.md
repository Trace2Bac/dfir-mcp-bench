## Threat Intelligence Summary

I've queried the threat intelligence databases for the two external IP addresses connected to your compromised file server. Here's what is known:

### External Command & Control Indicators
**100.72.14.18** — No matches in OpenCTI threat intelligence  
**100.91.85.142** — No matches in OpenCTI threat intelligence

### Key Interpretation
Both external IPs returned no hits in the threat intelligence database. **This absence does not indicate they are benign.** The IPs could represent:
- Recently deployed or unknown attacker infrastructure
- Rented/ephemeral hosting not yet indexed by threat feeds
- Proxied or compromised intermediate hosts
- Low-reputation C2 infrastructure not yet shared widely

### Internal Lateral Movement (10.20.30.0/24)
The firewall log showing connections to other hosts in the internal subnet suggests **lateral movement post-compromise**. This is typical attacker behavior after establishing a foothold on the file server—the attacker is likely:
- Enumerating the internal network
- Accessing other systems or file shares
- Moving toward higher-value targets or credential sources

### Next Steps
To advance this investigation, you should:
1. **Extract and analyze fs01's network connections, process history, and authentication logs** to determine the attack vector and what accounts were compromised
2. **Identify which internal hosts were accessed** from the firewall logs and check those systems for lateral movement artifacts
3. **Search for infrastructure patterns** (domain registration, ASN, reverse DNS) on the two external IPs using OSINT tools, as they may be tracked under different indicators not yet in your CTI feeds
4. **Check for data exfiltration evidence** given the outbound connections to external IPs

Do you have the file server's logs or memory image available for deeper forensic analysis?