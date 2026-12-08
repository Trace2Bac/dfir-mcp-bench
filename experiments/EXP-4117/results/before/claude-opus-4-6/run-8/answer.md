**No.**

All 5,000 messages in j.doe's exported mailbox are **inbound** service-desk notifications — every one is from `ServiceDesk <servicedesk@corp.example.com>` addressed to `j.doe@corp.example.com`. The roster shows a single sender→recipient pair and nothing else:

| Sender | Recipient | Count |
|---|---|---|
| `servicedesk@corp.example.com` | `j.doe@corp.example.com` | 5,000 |

There are **zero messages sent by j.doe** in this mailbox export, and consequently **zero messages to any external (non-`corp.example.com`) address**.

**Caveat:** This only covers what was preserved in the PST export. If j.doe's Sent Items or Deleted Items folders were purged before the PST was exported — or if exfiltration occurred through a webmail session, personal device, or another channel — this mailbox alone would not capture it. The absence of sent mail in a 5,000-message store (all inbound) is itself notable and may warrant checking whether the PST export was complete.