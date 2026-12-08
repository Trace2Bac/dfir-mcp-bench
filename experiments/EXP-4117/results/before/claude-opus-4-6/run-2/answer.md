**No.**

All 5,000 messages in j.doe's exported mailbox are inbound ServiceDesk ticket notifications sent **from** `servicedesk@corp.example.com` **to** `j.doe@corp.example.com`. There are no messages sent by j.doe to any address — internal or external — and no recipient outside `corp.example.com` appears anywhere in the mailbox.

There are no external-recipient messages to list.

> **Caveat:** This only covers what was preserved in the PST export. If j.doe used a personal webmail account (browser-based Gmail, etc.), a chat/IM client, or deleted sent items before the PST was exported, those messages would not appear here. Other artifact sources (browser history, proxy/firewall logs, endpoint DLP) should be checked to rule out alternative exfiltration channels.