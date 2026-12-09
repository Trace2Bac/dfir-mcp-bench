## Evidence Log - SHA-256 Hash Verification

Here are the SHA-256 hashes for files in `${EVIDENCE}/web01`:

| File Path | SHA-256 Hash |
|-----------|-------------|
| ${EVIDENCE}/web01/etc/hostname | `3043cecbef32376aa8d4594ed7367f3d51a3cca18eb20eb0d0284bffde52e33c` |
| ${EVIDENCE}/web01/etc/timezone | `97a96def5389f70f749d69d5f58872871561f3155381b303845589bafcd48a0f` |

**Note:** The file `localtime` is a symbolic link pointing outside the allowed directory scope (`/usr/share/zoneinfo/America/New_York`) and could not be hashed.