**Yes.** j.doe sent email to an address outside `corp.example.com`.

---

### External message found

| Field | Value |
|---|---|
| **Date** | Fri, 06 Nov 2026 22:47:35 UTC |
| **From** | John Doe \<j.doe@corp.example.com\> |
| **To** | jdoe.home@mail.example.net |
| **Subject** | docs |
| **Body** | "for the weekend" |
| **Attachment** | **Yes** (attachment present) |

This is the only message in the Sent Items folder addressed to a non-`corp.example.com` recipient. The recipient address (`jdoe.home@mail.example.net`) appears to be a personal account belonging to j.doe. The message was sent on a Friday evening, carried an attachment, and had a terse subject/body consistent with self-forwarding documents — all of which align with the concern about data exfiltration.

The remaining two sent messages went to internal addresses (`m.lee@corp.example.com` and `servicedesk@corp.example.com`).