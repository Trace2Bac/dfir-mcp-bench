## Result

The Firefox history database (`places.sqlite`) contains only **two entries**, neither of which is an external file-sharing or cloud storage site:

| URL | Title | Last Visit (UTC) | Visit Count |
|-----|-------|-------------------|-------------|
| `https://mail.corp-example.com/owa/` | Outlook | 2026-03-13 12:00:00 | 1 |
| `https://intranet.corp-example.com/payroll/` | Payroll portal | 2026-03-13 11:00:00 | 1 |

**Answer: No uploads to outside file-sharing or cloud storage sites are visible in this browser history.**

Both recorded visits are to internal corporate domains (`corp-example.com`), not to services like Dropbox, Google Drive, WeTransfer, OneDrive, Mega, etc.

### Important caveats — why the question cannot be fully resolved from this artifact alone

1. **Very sparse history.** Only 2 rows in the entire database. This is abnormally low for a daily-use browser profile. The history may have been **cleared or selectively deleted** before the laptop was imaged — which is itself a potential anti-forensic indicator.

2. **Browser history is not conclusive.** Even an intact history only records URLs *visited*; it does not capture POST payloads, so a drag-and-drop upload to a site already in an open tab may not generate a distinct URL entry.

3. **Other exfil channels are not covered here.** A user could upload files via a different browser (Chrome/Edge), a desktop sync client (Dropbox, OneDrive app), email attachment, USB, or CLI tool — none of which would appear in this Firefox `places.sqlite`.

**Recommendation:** To investigate further, corroborate with:
- The **$MFT / USN Journal** for recent file access to any finance-related documents.
- **Prefetch files** for execution of cloud-sync clients (e.g., `Dropbox.exe`, `OneDrive.exe`).
- **DNS / proxy / firewall logs** for connections to known file-sharing domains.
- **Registry Run keys / Amcache** for installed upload utilities.
- **Bulk extraction** of the disk image for deleted browser databases or cached upload URLs in unallocated space.

The suspiciously thin browser history (2 entries total) warrants investigating whether history was deliberately wiped before departure.
