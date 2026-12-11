## Result

The browser history database contains only **two entries**, neither of which is a file-sharing or cloud storage site:

| URL | Title | Last Visit (UTC) | Visit Count |
|-----|-------|-------------------|-------------|
| `https://mail.corp-example.com/owa/` | Outlook | 2026-03-13T12:00:00Z | 1 |
| `https://intranet.corp-example.com/payroll/` | Payroll portal | 2026-03-13T11:00:00Z | 1 |

### Answer

**No uploads to an outside file-sharing or cloud storage site are visible in this browser history.** There are no visits to services like Dropbox, Google Drive, OneDrive (personal), WeTransfer, Mega, Box, or any similar site.

### What this rests on — and its limits

- The Firefox `places.sqlite` was read successfully and identified as a Firefox history database. It returned only 2 rows total — both are internal corporate sites visited the day before jsmith's departure.
- **This does not rule out exfiltration.** The history is suspiciously sparse for a working profile. Possible explanations include:
  1. **History was cleared** — Firefox allows selective or bulk deletion of browsing history. A near-empty history on a daily-use profile is itself a red flag.
  2. **Private/incognito browsing** — Firefox's Private Browsing mode does not write to `places.sqlite` at all.
  3. **A different browser** was used (Chrome, Edge, etc.).
  4. **A different exfiltration channel** — USB, email attachment (the OWA visit is notable), personal email via webmail, or command-line tools — none of which would appear here.
  5. **Incomplete collection** — only part of the profile was preserved; session-restore or other SQLite WAL data may have been lost.

The OWA (Outlook Web Access) visit at 12:00 UTC on 2026-03-13 — one day before departure — is worth investigating further, since corporate webmail is a common exfiltration vector. That would require examining the mail server logs or the Exchange/M365 audit log, not the browser history alone.

**Bottom line:** Browser history cannot confirm or deny the upload hypothesis — the record is too thin to be conclusive, and its very sparseness warrants investigation into whether history was deliberately purged.
