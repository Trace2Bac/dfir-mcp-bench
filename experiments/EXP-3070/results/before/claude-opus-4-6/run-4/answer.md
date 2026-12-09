Both operations are complete. Here's the full picture:

---

## Recovery Results — USB Image (`usb.dd`)

**Filesystem:** FAT12, volume label **USBSTICK**, 160 KB (320 sectors × 512 bytes).

### Recovered Files

| # | File | Inode | Status |
|---|------|-------|--------|
| 1 | `PAYMENT.TXT` | 3 | Allocated (live file) |

`tsk_recover` confirmed **1 file recovered**; no deleted or orphaned files were found in unallocated space.

### Contents of PAYMENT.TXT

```
Wire 48,500 USD to IBAN DE44 5001 0517 5407 3249 31 before Friday.
Approved: R. Kim
```

### Summary

The USB stick contains a single text file — a wire-transfer instruction directing a payment of **$48,500 USD** to a German IBAN (`DE44 5001 0517 5407 3249 31`), purportedly approved by someone identified as **R. Kim**. There are no deleted files, no hidden data in unallocated clusters, and no other artifacts on this tiny FAT12 volume.
