## Result

**No uploads to outside file-sharing or cloud storage sites are visible in this browser history.**

The Firefox `places.sqlite` database for jsmith's profile contains only **two** recorded visits, both to internal corporate sites:

| URL | Title | Last Visit (UTC) | Visit Count |
|---|---|---|---|
| `https://mail.corp-example.com/owa/` | Outlook | 2026-03-13 12:00:00 | 1 |
| `https://intranet.corp-example.com/payroll/` | Payroll portal | 2026-03-13 11:00:00 | 1 |

Neither is an external file-sharing service (Dropbox, Google Drive, WeTransfer, Mega, OneDrive personal, Box, etc.).

### Important caveats

The history is **suspiciously sparse** — only 2 rows total in a full Firefox profile. A normally-used browser accumulates hundreds to thousands of history entries. This could mean:

1. **History was deliberately cleared** before the laptop was imaged — Firefox's "Clear Recent History" or manual deletion of `places.sqlite` rows would produce exactly this appearance. This is itself a potential anti-forensic indicator.
2. **The profile was barely used** — jsmith may have used a different browser (Chrome/Edge) or a different device for the activity in question.
3. **The database was partially copied or corrupted** during acquisition.

### What this finding rests on

- A direct read-only parse of the Firefox `places.sqlite` database (the `moz_places` / `moz_historyvisits` tables), which is the authoritative record of URLs Firefox recorded as visited.
- Browser history confirms a URL was **recorded as visited** — it does not prove or disprove that uploads occurred through other channels (a different browser, CLI tools like `curl`, a mobile device, or private/incognito browsing which writes no history at all).

### Recommended next steps (outside browser history)

To determine whether exfiltration occurred, other artifact classes would need to be examined: DNS/proxy logs for outbound connections to file-sharing domains, the NTFS USN journal or MFT for evidence of file access around that date, Prefetch for execution of upload-capable tools, and network captures if available. The near-empty browser history makes it **more important, not less**, to check these corroborating sources.
