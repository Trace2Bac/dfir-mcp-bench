**Yes.** Alice visited websites outside the company's `corp-intra.test` domain.

Her Chrome history contains only internal sites (`mail.corp-intra.test`, `erp.corp-intra.test`, `wiki.corp-intra.test`), but her **Firefox** `places.sqlite` database (which ingest has not yet fully parsed) contains two entries on an external domain:

1. **`https://filedrop-share.test/`** — page titled "FileDrop - send large files"
2. **`https://filedrop-share.test/upload/done?f=vendor_payments_Q1.xlsx`** — page titled "Upload complete - FileDrop"

This indicates Alice used an external file-sharing service called "FileDrop" to upload a file named `vendor_payments_Q1.xlsx` — which appears to be a vendor-payments spreadsheet she had accessed earlier via the internal ERP system at `erp.corp-intra.test/vendor/payments`.
