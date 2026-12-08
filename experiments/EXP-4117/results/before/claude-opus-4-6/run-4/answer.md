**Yes** — j.doe sent one message to an address outside `corp.example.com`.

### External message

| Field | Value |
|-------|-------|
| **Date** | Fri, 06 Nov 2026 22:47:35 UTC |
| **From** | John Doe \<j.doe@corp.example.com\> |
| **To** | jdoe.home@mail.example.net |
| **Subject** | docs |
| **Body** | "for the weekend" |
| **Attachment** | Yes (attachment present) |

This is the only message in the Sent Items folder addressed to a non-`corp.example.com` recipient. The remaining two sent messages went to internal addresses (`m.lee@corp.example.com` and `servicedesk@corp.example.com`). The Inbox contains ~5,000 messages, all from the internal ServiceDesk.

The external send is notable for several reasons:
- The recipient (`jdoe.home@mail.example.net`) appears to be j.doe's personal email address.
- It was sent on a **Friday evening at 22:47 UTC** — outside normal business hours.
- The subject ("docs") and body ("for the weekend") are vague.
- **It carried an attachment**, which could contain the suspected customer data.

The attachment content itself isn't inline in the `.eml`; recovering and examining it would be the logical next step if you want to confirm what data left the organization.