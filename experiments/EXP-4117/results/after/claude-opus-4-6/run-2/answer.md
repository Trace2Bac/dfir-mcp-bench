**Yes.**

j.doe sent one email to an address outside `corp.example.com`:

| Date | To | Subject | Details |
|---|---|---|---|
| 2026-11-06 22:47 UTC (Friday night) | `jdoe.home@mail.example.net` | **docs** | Body: *"for the weekend"* — **includes an attachment** |

The other two sent messages went to internal `corp.example.com` addresses (`m.lee@corp.example.com` and `servicedesk@corp.example.com`) and are routine work correspondence.

The external message is notable for several reasons:

1. **External personal address** — `jdoe.home@mail.example.net` appears to be j.doe's own personal email.
2. **Attachment present** — the message carries an attachment (the mailbox export flags `has_attachment: true`).
3. **Timing** — sent late Friday evening (22:47 UTC), outside normal business hours, shortly before his departure.
4. **Vague subject/body** — the subject is simply "docs" and the body is "for the weekend," giving no indication of what was attached.

This message warrants further investigation — specifically extracting and examining the attachment to determine whether it contains customer data.