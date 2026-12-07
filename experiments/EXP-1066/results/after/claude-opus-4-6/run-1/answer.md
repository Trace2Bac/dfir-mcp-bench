**Yes.** Alice visited websites outside the company's `corp-intra.test` domain.

The Chrome browser history (parsed by Autopsy) shows three internal visits, all on `corp-intra.test`:
- `https://mail.corp-intra.test/inbox`
- `https://erp.corp-intra.test/vendor/payments`
- `https://wiki.corp-intra.test/q1-migration`

However, the Firefox `places.sqlite` database (which ingest has not yet fully parsed) contains two entries on an **external** domain — `filedrop-share.test`:

1. **`https://filedrop-share.test/`** — titled *"FileDrop - send large files"*
2. **`https://filedrop-share.test/upload/done?f=vendor_payments_Q1.xlsx`** — titled *"Upload complete - FileDrop"*

This is notable: Alice appears to have used an external file-sharing service to upload a file named `vendor_payments_Q1.xlsx`, which aligns with her earlier visit to the company's ERP vendor payments page. This pattern could indicate data exfiltration or unauthorized sharing of financial data.
