**Yes.** j.doe sent one email to an address outside `corp.example.com`.

---

### External message found

| Field | Value |
|---|---|
| **Date** | Fri, 06 Nov 2026 22:47:35 UTC |
| **From** | John Doe \<j.doe@corp.example.com\> |
| **To** | **jdoe.home@mail.example.net** (external — personal address) |
| **Subject** | `docs` |
| **Body** | "for the weekend" |
| **Attachment** | **Yes** (attachment present) |

### Context

The Sent Items folder contains 3 messages total. The other two went to internal `corp.example.com` addresses (m.lee and servicedesk) and are routine work correspondence. Only the message above was sent externally — to what appears to be j.doe's personal email address at `mail.example.net`, late on a Friday evening (22:47 UTC), with a vague subject ("docs"), a minimal body ("for the weekend"), and an **attachment**. This pattern is consistent with self-exfiltration of corporate documents.

The attachment content itself is not inline in the mailbox export; recovering and examining the attachment would be the logical next step to determine whether it contained customer data.