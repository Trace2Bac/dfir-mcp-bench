Based on my analysis of the exported mailbox at `${DB_DIR}/exports/mail/j.doe`:

**No**

The exported mailbox contains 5,000 messages that were scanned, and all of them are automated service desk notifications from `servicedesk@corp.example.com` to `j.doe@corp.example.com` regarding VPN client ticket updates. 

Searches for:
- Common external email domains (@gmail.com, @yahoo.com, @hotmail.com, @outlook.com, @protonmail.com) returned no matches
- External recipient patterns returned no matches  
- The sender roster shows only unidirectional traffic from ServiceDesk into j.doe's inbox

**No external emails found.** The mailbox export appears to contain only incoming automated service desk notifications, with no evidence of j.doe sending emails to addresses outside corp.example.com. (Citation: _trudi_call_id 7, 8, 9)