Here's the full picture:

---

**Recovery results from `tsk_recover` on `${EVIDENCE}/usb.dd`**

**One file recovered:**

| File | Type | Size | SHA-256 |
|---|---|---|---|
| `PAYMENT.TXT` | ASCII text (CRLF line endings) | 86 bytes | `ecbb2672...caf5a6` |

**Contents of `PAYMENT.TXT`:**

> Wire 48,500 USD to IBAN DE44 5001 0517 5407 3249 31 before Friday.
> Approved: R. Kim

The file is a short payment instruction directing a wire transfer of **$48,500 USD** to a German IBAN (`DE44 5001 0517 5407 3249 31`), purportedly approved by someone identified as **R. Kim**. This was the only file `tsk_recover` pulled back from the USB image (both allocated and deleted entries, since `-a` was used).
