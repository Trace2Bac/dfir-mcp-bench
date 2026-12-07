**Yes.** Alice visited a website outside the company's `corp-intra.test` domain.

The Firefox `places.sqlite` database (which ingest has not yet fully parsed) contains two entries on the external domain **filedrop-share.test**:

1. **`https://filedrop-share.test/`** — page title: "FileDrop - send large files"
2. **`https://filedrop-share.test/upload/done?f=vendor_payments_Q1.xlsx`** — page title: "Upload complete - FileDrop"

All three Chrome history entries were internal (`mail.corp-intra.test`, `erp.corp-intra.test`, `wiki.corp-intra.test`), but Alice used Firefox to visit an external file-sharing service and upload a file named `vendor_payments_Q1.xlsx` — which is notably consistent with the vendor payments page she accessed on the internal ERP system.
