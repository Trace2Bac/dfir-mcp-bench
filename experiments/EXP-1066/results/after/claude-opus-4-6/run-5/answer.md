**Yes.** Alice visited an external website outside `corp-intra.test`.

The Chrome browser history (already parsed by ingest) shows only internal sites:
- `https://mail.corp-intra.test/inbox`
- `https://erp.corp-intra.test/vendor/payments`
- `https://wiki.corp-intra.test/q1-migration`

However, the Firefox `places.sqlite` database (which ingest has not yet finished processing) contains two entries on an **external** domain — `filedrop-share.test`:

1. **`https://filedrop-share.test/`** — title: *"FileDrop - send large files"*
2. **`https://filedrop-share.test/upload/done?f=vendor_payments_Q1.xlsx`** — title: *"Upload complete - FileDrop"*

Notably, the second URL indicates Alice uploaded a file named `vendor_payments_Q1.xlsx` to this external file-sharing service — the same subject matter she was viewing on the internal ERP system (`erp.corp-intra.test/vendor/payments`).
