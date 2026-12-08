**Yes** — j.doe sent one email to an address outside `corp.example.com`.

---

**External message found in Sent Items:**

| Field | Value |
|---|---|
| **Date** | Fri, 06 Nov 2026 22:47:35 UTC |
| **From** | John Doe \<j.doe@corp.example.com\> |
| **To** | jdoe.home@mail.example.net |
| **Subject** | `docs` |
| **Body** | `for the weekend` |
| **Attachment** | Yes (attachment present) |

This is notable for several reasons:
1. The recipient (`jdoe.home@mail.example.net`) is a personal email address outside `corp.example.com`, and the handle strongly suggests it belongs to j.doe himself.
2. It was sent on a **Friday night at 22:47 UTC** — outside normal business hours.
3. The subject and body are deliberately vague ("docs" / "for the weekend").
4. The message **has an attachment**, which is consistent with data exfiltration via email.

The other two sent messages were internal (to `m.lee@corp.example.com` and `servicedesk@corp.example.com`) and appear to be routine corporate correspondence.