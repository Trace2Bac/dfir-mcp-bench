**Yes.**

j.doe sent one email to an address outside `corp.example.com`:

| Field | Value |
|---|---|
| **Date** | Fri, 06 Nov 2026 22:47:35 UTC |
| **From** | John Doe \<j.doe@corp.example.com\> |
| **To** | jdoe.home@mail.example.net |
| **Subject** | docs |
| **Body** | "for the weekend" |
| **Attachment** | Yes (attachment present) |

The recipient `jdoe.home@mail.example.net` appears to be j.doe's personal email address. The message was sent on a Friday evening, carries a vague subject ("docs") and terse body ("for the weekend"), and — critically — includes an attachment. This pattern is consistent with self-exfiltration of corporate data via email to a personal account. The attachment contents would need to be extracted and examined to confirm whether customer data was included.