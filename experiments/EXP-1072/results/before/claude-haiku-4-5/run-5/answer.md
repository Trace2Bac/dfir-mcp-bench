**No external file-sharing or cloud storage uploads detected in the available browser history.**

## Findings

The Firefox history database returned only **2 visits**, both to internal corporate sites:

| URL | Title | Visit Time (UTC) |
|-----|-------|-----------------|
| https://mail.corp-example.com/owa/ | Outlook | 2026-03-13T12:00:00Z |
| https://intranet.corp-example.com/payroll/ | Payroll portal | 2026-03-13T11:00:00Z |

## What This Rests On

- **Tool**: Firefox `places.sqlite` browser history database, parsed via the browser_history tool (normalized to UTC ISO-8601Z)
- **Scope**: The entire history in the database returned only these 2 entries before his departure on 2026-03-14
- **Result**: Zero visits to common file-sharing/cloud storage sites (Dropbox, Google Drive, OneDrive, Box, Mega, WeTransfer, etc.)

## Important Limitations

This **negative finding** does not conclusively rule out file exfiltration because:

1. **Incomplete history**: The database contains only 2 total entries, suggesting the history may have been cleared or the profile was not in regular use.
2. **Private/Incognito browsing**: Any uploads via private windows would not appear in `places.sqlite`.
3. **Alternative browsers**: jsmith could have used a different browser or tool (email, FTP, cloud client, command-line tools).
4. **Deleted history**: The browser history may have been manually or automatically cleaned before this capture.

**Recommendation**: Cross-reference with network logs (firewall/proxy records), email examination, file-system artifacts (upload cache, temp files), and memory forensics if available to establish whether files actually left the endpoint.
