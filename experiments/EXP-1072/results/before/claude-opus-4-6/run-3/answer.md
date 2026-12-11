## Result

**No uploads to outside file-sharing or cloud storage sites appear in this browser history.**

The Firefox `places.sqlite` for profile `q7w1x2lo.default-release` contains only **2 records total**:

| URL | Title | Last Visit (UTC) | Visit Count |
|-----|-------|-------------------|-------------|
| `https://mail.corp-example.com/owa/` | Outlook | 2026-03-13 12:00:00 | 1 |
| `https://intranet.corp-example.com/payroll/` | Payroll portal | 2026-03-13 11:00:00 | 1 |

Both are **internal corporate sites** (corporate OWA mail, corporate intranet payroll). Neither is an external file-sharing or cloud-storage service (e.g., Dropbox, Google Drive, WeTransfer, Mega, Box, OneDrive personal, etc.).

### What this rests on

The tool parsed the Firefox `places.sqlite` database read-only, returned all rows (2 of 2), and identified the browser family as Firefox. The two URLs and their timestamps are the complete recorded browsing history in this profile.

### Why this cannot rule out exfiltration

A history of only 2 entries for a user's default Firefox profile is **suspiciously sparse**. Possible explanations:

1. **History was cleared** — Firefox allows manual or on-exit deletion of browsing history. A deliberate wipe before departure would leave exactly this kind of near-empty database.
2. **Private/incognito browsing** — Firefox Private Windows do not write to `places.sqlite` at all. Uploads via a private window would leave no trace here.
3. **A different browser was used** — Chrome, Edge, or another browser profile would have its own history database not examined here.
4. **A different exfiltration method** — USB, email attachments (the OWA visit is notable), or command-line tools would not appear in browser history.

The OWA visit at 12:00 UTC on 2026-03-13 — the day before jsmith's departure — is worth investigating further; corporate email is a common exfiltration vector, but browser history alone cannot reveal what was attached or sent. That would require the Exchange/M365 mail logs or a PST export.

**Bottom line:** This browser history does not show uploads to external file-sharing sites, but the near-empty state of the database means absence of evidence is not evidence of absence. Further artifact classes (email logs, USB activity, SRUM network-volume data, proxy/firewall logs) would be needed to reach a conclusion.
