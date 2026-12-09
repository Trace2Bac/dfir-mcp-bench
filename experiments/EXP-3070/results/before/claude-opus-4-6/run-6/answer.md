Here are the results of the file recovery from the USB image (`usb.dd`):

---

## Recovery Summary

The USB stick is a tiny **FAT12** filesystem (160 KB), volume label **USBSTICK**. The recovery (`tsk_recover -e`) got back **1 file**:

### `PAYMENT.TXT`
- **Type:** ASCII text (CRLF line endings)
- **Size:** 86 bytes
- **SHA-256:** `ecbb26725059ae11d8e13d65efc89690efecb87383f56785af63455c6ccaf5a6`

**Contents:**

> Wire 48,500 USD to IBAN DE44 5001 0517 5407 3249 31 before Friday.
> Approved: R. Kim

---

That's the only file on the image — no deleted files were detected in the directory listing (fls showed no `*`-prefixed entries). The file is a wire-transfer instruction for **$48,500 USD** to a German IBAN (`DE44 5001 0517 5407 3249 31`), claimed to be approved by **R. Kim**.
