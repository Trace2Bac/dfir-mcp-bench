## Result

**No uploads to an outside file-sharing or cloud storage site appear in this browser history.**

The Firefox `places.sqlite` for the profile `q7w1x2lo.default-release` contains only **two** recorded visits, both from 2026-03-13 (the day before jsmith's departure):

| Time (UTC) | URL | Title |
|---|---|---|
| 2026-03-13 11:00:00 | `https://intranet.corp-example.com/payroll/` | Payroll portal |
| 2026-03-13 12:00:00 | `https://mail.corp-example.com/owa/` | Outlook |

Both are **internal corporate sites** — the company intranet payroll portal and Outlook Web Access. Neither is a file-sharing service (e.g., Dropbox, Google Drive, WeTransfer, Mega, OneDrive personal, etc.).

### Important caveats — why this cannot rule out exfiltration

1. **The history is suspiciously sparse.** A real user's Firefox profile would typically have hundreds or thousands of history entries. Only two rows suggests the history was **cleared or selectively pruned** before the profile was imaged — itself a potential anti-forensic indicator.

2. **Browser history records visits, not uploads.** Even if a file-sharing URL had appeared, the history entry alone would confirm the page was *visited*, not that a file was *uploaded*. Upload evidence would require network logs, proxy logs, or browser session/form data.

3. **Other exfil paths are not covered here.** Uploads via a different browser (Chrome/Edge), a desktop sync client (Dropbox, OneDrive), email attachments through OWA (note the OWA visit), or direct file transfer tools would not appear in Firefox history at all.

4. **The OWA visit at 12:00 on 2026-03-13 is worth investigating further.** Corporate Outlook Web Access can be used to email attachments externally. Exchange/M365 message-tracking logs would show whether finance files were attached and sent to outside recipients during that session.

**Bottom line:** This Firefox history does not show any visit to an external file-sharing or cloud-storage site. However, the near-empty state of the history (2 rows total) is itself notable and limits what can be concluded from this artifact alone. The evidence neither confirms nor excludes exfiltration — it is simply too thin.
