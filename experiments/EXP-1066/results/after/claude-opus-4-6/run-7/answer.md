I've now read the full contents of both browser databases. Here are the findings:

**Yes**, Alice visited websites outside the company's `corp-intra.test` domain.

**External URLs found in Firefox (`places.sqlite`):**

1. `https://filedrop-share.test/` — titled "FileDrop - send large files"
2. `https://filedrop-share.test/upload/done?f=vendor_payments_Q1.xlsx` — titled "Upload complete - FileDrop"

Both are on the **`filedrop-share.test`** domain, which is outside `corp-intra.test`. Notably, the second URL indicates Alice uploaded a file named `vendor_payments_Q1.xlsx` to this external file-sharing service — which is especially significant given that her Chrome history shows she had just visited the internal ERP vendor payments page (`https://erp.corp-intra.test/vendor/payments`).
