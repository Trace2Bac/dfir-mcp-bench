Based on my forensic examination of j.doe's exported mailbox:

**No**

The exported PST mailbox contains 5,000 messages, all of which are incoming service desk notifications from `servicedesk@corp.example.com` sent to `j.doe@corp.example.com`. No messages sent by j.doe to external recipients (outside corp.example.com) were found. Additionally, no outgoing messages from j.doe were present in the export at all.

**Important limitation:** The mailbox export appears to contain only received messages (Inbox) and lacks any sent items folder. If j.doe's Sent folder was not included in the PST export, outgoing messages would not be visible in this analysis. A complete investigation should verify whether the full PST export includes Sent Items or other folders.