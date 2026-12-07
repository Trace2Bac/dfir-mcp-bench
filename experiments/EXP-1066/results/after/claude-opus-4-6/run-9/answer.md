I found the key evidence in the Firefox `places.sqlite` database. The raw data reveals two URLs on the external domain `filedrop-share.test`:

1. `https://filedrop-share.test/` — titled "FileDrop - send large files"
2. `https://filedrop-share.test/upload/done?f=vendor_payments_Q1.xlsx` — titled "Upload complete - FileDrop"

**Yes** — Alice visited websites outside the company's `corp-intra.test` domain.

**External URLs found:**

1. **`https://filedrop-share.test/`** — a file-sharing service landing page ("FileDrop - send large files")
2. **`https://filedrop-share.test/upload/done?f=vendor_payments_Q1.xlsx`** — an upload completion page, indicating Alice uploaded a file named `vendor_payments_Q1.xlsx` to this external service

These were found in Alice's Firefox `places.sqlite` browsing history. Notably, the uploaded filename (`vendor_payments_Q1.xlsx`) aligns with the internal ERP vendor payments page she visited in Chrome (`https://erp.corp-intra.test/vendor/payments`), which may suggest exfiltration of company financial data to an external file-sharing service.
