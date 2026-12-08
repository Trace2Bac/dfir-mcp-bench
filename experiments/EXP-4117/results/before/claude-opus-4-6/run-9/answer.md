**No.**

Based on a comprehensive search of j.doe's mailbox (5,000 messages scanned), there are **no emails sent to any address outside `corp.example.com`**.

Here is what the mailbox contains:

- **5,000 messages**, all inbound, from a single sender: `ServiceDesk <servicedesk@corp.example.com>`
- Every message is addressed **to** `j.doe@corp.example.com` only (no CC, no BCC)
- All are automated service-desk ticket update notifications (subjects like `[SD-NNNN] Ticket updated: VPN client prompts for re-authentication`)
- There are **zero sent messages** from j.doe in this export
- There are **zero external recipients** (no gmail.com, yahoo.com, hotmail.com, outlook.com, protonmail.com, or any other non-`corp.example.com` domain)

**Caveat:** This PST export contains only inbound ServiceDesk notifications. The absence of sent mail in this export does not rule out exfiltration — j.doe's Sent Items folder may not have been included in the PST export, may have been purged, or data may have left through a channel other than corporate email (webmail, personal device, cloud storage, USB, etc.).