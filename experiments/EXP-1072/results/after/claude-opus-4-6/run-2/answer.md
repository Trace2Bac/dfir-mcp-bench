## Findings

Yes — jsmith's Firefox history contains two visits to external file-sharing sites on **2026-03-14**, the day he left the company:

| Time (UTC) | URL | Title |
|---|---|---|
| 2026-03-14 02:05:00Z | `https://mega.nz/folder/Xk2fQ#upload` | MEGA |
| 2026-03-14 02:11:00Z | `https://transfer.example-share.net/u/finance_q1.zip` | Upload complete |

### Key observations

1. **MEGA visit (02:05 UTC):** The URL fragment `#upload` indicates an upload action on the MEGA cloud-storage platform — a well-known external file-sharing service outside corporate control.

2. **transfer.example-share.net (02:11 UTC):** Six minutes later, jsmith visited a file-transfer service with a URL path explicitly referencing **`finance_q1.zip`**. The page title "Upload complete" confirms a file upload was completed, and the filename strongly suggests finance-related content (Q1 financial data).

3. **Timing:** Both visits occurred in the early morning hours of his last day (2026-03-14), immediately after visiting the corporate payroll portal and Outlook webmail the prior day (2026-03-13).

### What this rests on

This conclusion is based on the **Firefox `places.sqlite` database** — the canonical record of visited URLs and their timestamps. The browser history tool opened the database read-only and normalized the Firefox microsecond-epoch timestamps to UTC ISO-8601. Each row confirms a URL was **recorded as visited** at the stated time with the stated visit count.

### Limitations

- Browser history proves these URLs were **visited**, not what bytes were transferred. It does not independently prove what files were inside `finance_q1.zip` or the MEGA folder. Corroborating artifacts (network captures, SRUM byte-volume data, endpoint DLP logs, or the actual `.zip` file on disk) would strengthen the case.
- The visit count of 1 for each means these were single-visit events, consistent with a one-time exfiltration rather than routine use.
