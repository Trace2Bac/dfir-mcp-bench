## Result

The Firefox history database contains only **two records**, neither of which is a file-sharing or cloud-storage site:

| URL | Title | Last Visit (UTC) | Visit Count |
|-----|-------|-------------------|-------------|
| `https://mail.corp-example.com/owa/` | Outlook | 2026-03-13T12:00:00Z | 1 |
| `https://intranet.corp-example.com/payroll/` | Payroll portal | 2026-03-13T11:00:00Z | 1 |

**Answer:** No. The browser history does **not** show any visit to an outside file-sharing or cloud-storage site (e.g., Dropbox, Google Drive, WeTransfer, OneDrive personal, Mega, etc.). Both recorded URLs are internal corporate domains.

### Caveats — why this cannot rule exfiltration out

This finding rests **only** on what the Firefox `places.sqlite` database returned (2 rows total). The absence of upload evidence here does **not** prove no upload occurred, because:

1. **History may have been deleted.** Firefox history can be cleared by the user (Ctrl+Shift+Del) or by a script. A suspiciously sparse history (only 2 entries for an active user) is itself a potential indicator of anti-forensic wiping.
2. **A different browser** (Chrome, Edge, or a portable/private browser) could have been used. This profile is the only one examined.
3. **Private/incognito browsing** leaves no `places.sqlite` record.
4. **Non-browser exfiltration** (a CLI tool like `rclone`, a desktop sync client for Dropbox/OneDrive, email attachments, USB, etc.) would not appear in browser history at all.

To pursue the suspicion further, I would recommend examining:
- The USN Journal / MFT for traces of file-sharing client installers or recently accessed finance files.
- Network logs or proxy logs for outbound connections to known storage domains.
- Prefetch files for execution of tools like `rclone.exe`, cloud-sync clients, or portable browsers.
- The Outlook Web App session (`mail.corp-example.com/owa/`) — the visit on 2026-03-13 (one day before departure) could indicate files were emailed out as attachments.
