**No.**

Based on a complete scan of j.doe's exported mailbox (5,000 messages), there are **no emails sent to any address outside `corp.example.com`**. Here is what the mailbox contains:

- **All 5,000 messages** are inbound notifications from `ServiceDesk <servicedesk@corp.example.com>` addressed to `j.doe@corp.example.com`.
- Every message is a service desk ticket update (subjects like `[SD-0]` through `[SD-xxxx] Ticket updated: VPN client prompts for re-authentication`).
- There are **zero sent messages** from j.doe in this export.
- There are **no external recipients** in To or CC fields.

**Caveat:** This mailbox export contains only received service desk notifications. If j.doe's Sent Items folder was not included in the PST export (or was purged before export), outbound email to external recipients would not appear here. You may want to check whether the PST export included the Sent Items folder, and also examine mail server/gateway logs for a complete picture of j.doe's outbound email activity.