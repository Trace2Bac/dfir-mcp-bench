## Result

**No uploads to outside file-sharing or cloud storage sites are visible in jsmith's Firefox history.**

The browser history database (`places.sqlite`) contains only **2 records**, both from **2026-03-13** (the day before jsmith left):

| Time (UTC) | URL | Title |
|---|---|---|
| 2026-03-13 11:00:00 | `https://intranet.corp-example.com/payroll/` | Payroll portal |
| 2026-03-13 12:00:00 | `https://mail.corp-example.com/owa/` | Outlook |

Both are **internal corporate sites** — the company intranet payroll portal and Outlook Web Access. Neither is an external file-sharing service (e.g., Dropbox, Google Drive, WeTransfer, Mega, OneDrive personal, etc.).

### Caveats — why this cannot rule out exfiltration

The history is suspiciously sparse — only 2 entries for an active user's default Firefox profile. This could mean:

1. **History was cleared.** Firefox allows selective or full history deletion. A deliberate wipe before departure would look exactly like this.
2. **A different browser was used.** Chrome, Edge, or another browser profile would not appear here.
3. **Private/incognito browsing.** Firefox Private Windows leave no history in `places.sqlite`.
4. **Upload via non-browser channel.** Desktop sync clients (Dropbox, OneDrive, Google Drive), CLI tools (`rclone`, `curl`), or email attachments through Outlook (the OWA visit at 12:00 is notable) would not produce a browser-history URL for a file-sharing site.

### What my answer rests on

This conclusion rests solely on the **browser_history** tool's read-only parse of `places.sqlite`, which returned all 2 rows (no limit truncation). The tool confirms the file is a valid Firefox history database. The absence of file-sharing URLs is a **confirmed browser-artifact fact** — but absence of evidence in a 2-row history is not evidence of absence. The OWA visit and the near-empty history together warrant further investigation of email logs, Prefetch files, USB activity, and network logs.
