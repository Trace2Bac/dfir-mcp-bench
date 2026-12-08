**No.**

The exported mailbox for j.doe contains **5,000 messages**, and every single one of them is **inbound** — sent *from* `servicedesk@corp.example.com` *to* `j.doe@corp.example.com`. There are zero messages where j.doe is the sender. No messages to any address outside `corp.example.com` (or inside, for that matter) were found.

**Summary of the mailbox:**

| Direction | From | To | Count |
|---|---|---|---|
| Inbound only | `servicedesk@corp.example.com` | `j.doe@corp.example.com` | 5,000 |
| Outbound | — | — | 0 |

**Caveat:** The absence of sent mail in this export does not mean j.doe never sent external email. The PST export may contain only the Inbox (or a filtered subset). Sent Items, Drafts, and Deleted Items folders may not have been included in the export, or may have been purged before export. To rule out external email exfiltration more conclusively, you should check the mail server's transport logs or a full mailbox export that includes all folders.