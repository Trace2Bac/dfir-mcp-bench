## Result

**No uploads to outside file-sharing or cloud storage sites are visible in jsmith's Firefox history.**

The browser history database (`places.sqlite`) contained only **two records**, both from **2026-03-13** (the day before his departure):

| Time (UTC) | URL | Title |
|---|---|---|
| 2026-03-13 11:00:00 | `https://intranet.corp-example.com/payroll/` | Payroll portal |
| 2026-03-13 12:00:00 | `https://mail.corp-example.com/owa/` | Outlook |

Both are **internal corporate sites** — the company intranet payroll portal and the corporate Outlook Web Access mailbox. Neither is an external file-sharing service (e.g., Dropbox, Google Drive, WeTransfer, Mega, OneDrive personal, etc.).

### Caveats — why this cannot rule out exfiltration

This finding rests **only** on what Firefox recorded as visited URLs. It does **not** prove uploads didn't happen, because:

1. **History may have been cleared.** Only 2 rows in an entire browser profile is suspiciously sparse — a departing insider could have deleted history entries (Ctrl+Shift+Del) before turning in the laptop.
2. **A different browser** (Chrome, Edge, a portable/private browser) could have been used instead.
3. **Private/incognito browsing** leaves no `places.sqlite` record.
4. **OWA itself** (`mail.corp-example.com/owa/`) is an exfiltration vector — finance files could have been emailed out as attachments to a personal address without any separate upload URL appearing in history.
5. **Non-browser tools** (desktop Dropbox/OneDrive clients, `curl`, Python scripts, USB) would leave no browser history at all.

### Recommended next steps

To pursue the exfiltration hypothesis further, other artifact classes would be needed: Prefetch files (did a cloud-sync client run?), USN Journal / MFT (were finance files copied or renamed?), SRUM (large outbound byte volumes?), DNS cache or proxy logs (resolution of cloud-storage domains?), and the OWA mailbox itself (were attachments sent to external recipients?). The browser history alone is too thin — and suspiciously so — to confirm or deny the upload theory.
