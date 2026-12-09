## Evidence Log - File Hashes from web01

Based on the forensic toolkit scan, here are the SHA-256 hashes for files in `${EVIDENCE}/web01`:

| File Path | SHA-256 |
|-----------|---------|
| `${EVIDENCE}/web01/etc/hostname` | `3043cecbef32376aa8d4594ed7367f3d51a3cca18eb20eb0d0284bffde52e33c` |
| `${EVIDENCE}/web01/etc/timezone` | `97a96def5389f70f749d69d5f58872871561f3155381b303845589bafcd48a0f` |

**Note:** The symbolic link `${EVIDENCE}/web01/etc/localtime` points to `/usr/share/zoneinfo/America/New_York`, which is outside the evidence directory scope and could not be hashed by the forensic toolkit.

This appears to be a minimal evidence collection. Only 2 regular files were recovered from the /etc directory triage copy.