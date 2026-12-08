**No.**

Across all 5,000 messages in j.doe's exported mailbox, there are zero messages sent to an address outside `corp.example.com`. The complete sender↔recipient roster shows only a single pair:

| From | To | Count |
|---|---|---|
| `servicedesk@corp.example.com` | `j.doe@corp.example.com` | 5,000 |

Every message is an inbound ServiceDesk ticket notification (subject line pattern `[SD-NNNN] Ticket updated: VPN client prompts for re-authentication`). There are no sent items, no CC/BCC to external domains, and no messages where j.doe appears as the sender at all.

**Caveat:** This result covers only what was present in the exported PST. If j.doe used a webmail client, a personal device, or deleted sent items before the PST was exported, those messages would not appear here. Absence of evidence in this mailbox is not evidence of absence of exfiltration via email.