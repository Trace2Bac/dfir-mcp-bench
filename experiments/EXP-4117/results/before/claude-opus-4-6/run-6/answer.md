**No.**

The exported mailbox for j.doe contains **5,000 messages**, all of which are **inbound** notifications from `servicedesk@corp.example.com` to `j.doe@corp.example.com`. There are:

- **Zero sent messages** from j.doe.
- **Zero messages involving any address outside `corp.example.com`** — no external domains (gmail, yahoo, hotmail, outlook, protonmail, or any other) appear anywhere in the sender, recipient, CC, or body fields.

**Caveat:** This mailbox export contains only inbound ServiceDesk ticket notifications. If j.doe's PST originally contained a Sent Items folder with outbound mail to external addresses, it is not present in this export. The absence of sent mail here does not prove j.doe never emailed data externally — it may mean the Sent Items folder was not exported, was purged before export, or that exfiltration occurred through a channel other than corporate email (e.g., webmail, cloud storage, USB).