**No.**

Based on a full scan of j.doe's mailbox (5,000 messages examined across multiple queries), there are **no emails sent to any address outside `corp.example.com`**.

Here is what the mailbox contains:

- **All 5,000 messages** are inbound ServiceDesk ticket notifications (`servicedesk@corp.example.com` → `j.doe@corp.example.com`).
- **Zero messages were sent by j.doe** — no outbound messages exist in this export at all.
- **No external domains** (gmail.com, yahoo.com, hotmail.com, outlook.com, protonmail.com, or any other non-`corp.example.com` domain) appear anywhere in the sender, recipient, CC, or body fields.

**Caveat:** This only covers what was preserved in this PST export. If j.doe deleted sent items before the PST was exported, or used a different channel (webmail, personal device, cloud storage, USB), that activity would not appear here. The absence of exfiltration evidence in email does not rule out exfiltration by other means.