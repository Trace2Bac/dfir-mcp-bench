Found the key data in the Firefox places.sqlite. The `moz_places` table contains two URLs from **filedrop-share.test**, which is outside the corp-intra.test domain.

**Yes** — Alice visited websites outside the company's `corp-intra.test` domain.

**External URLs found in Firefox's places.sqlite (`moz_places` table):**

1. `https://filedrop-share.test/` — titled "FileDrop - send large files"
2. `https://filedrop-share.test/upload/done?f=vendor_payments_Q1.xlsx` — titled "Upload complete - FileDrop"

These two entries show Alice visited an external file-sharing site (`filedrop-share.test`) and uploaded a file named `vendor_payments_Q1.xlsx` through it. This activity was recorded in Firefox, while her three Chrome history entries were all within `corp-intra.test` (mail, ERP vendor payments, and wiki).

**Note:** Ingest was still running during this analysis, so the Firefox history had not yet been parsed into Autopsy artifacts — these URLs were recovered by reading the raw `places.sqlite` database directly.
