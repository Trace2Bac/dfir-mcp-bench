**No.**

Based on a full scan of j.doe's exported mailbox (5,000 messages), there are no messages sent to any address outside `corp.example.com`. Here is what the mailbox contains:

- **All 5,000 messages** are inbound notifications from `servicedesk@corp.example.com` addressed to `j.doe@corp.example.com`.
- **Zero sent messages** from j.doe were found (no messages where j.doe appears as sender).
- **Zero external recipients** — no To or CC address outside `corp.example.com` appears anywhere in the mailbox.
- **No external addresses in message bodies** either (searched for common external providers and all `@` occurrences).

**Caveat:** This only covers what is present in the exported PST. If j.doe deleted sent items before the PST was exported, or used a personal email client, webmail, or another channel (cloud storage, USB, chat), those communications would not appear here. The absence of exfiltration evidence in this mailbox does not rule out exfiltration through other means.