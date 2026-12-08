**No.**

Across all 5,000 messages in j.doe's exported mailbox, there are **zero emails sent to an address outside `corp.example.com`**. Here is what the mailbox contains:

- **Sole sender:** `ServiceDesk <servicedesk@corp.example.com>`
- **Sole recipient:** `j.doe@corp.example.com`
- **Content:** 5,000 identical service-desk ticket update notifications (subjects `[SD-0]` through `[SD-4999]`, all "VPN client prompts for re-authentication", status "In progress").
- **No outbound messages from j.doe at all** — the mailbox contains only inbound notifications.
- **No external domains** (gmail, yahoo, hotmail, outlook, protonmail, etc.) appear in any To or Cc field.

**Caveat:** Absence of evidence is not evidence of absence. The PST export contains only j.doe's *inbox-side* service desk traffic. If j.doe used a Sent Items folder, it either wasn't exported, was purged before export, or the PST extraction didn't capture it. Email-based exfiltration cannot be ruled out from this mailbox alone — the mail server's SMTP logs or a DLP gateway would be more authoritative sources for outbound traffic.