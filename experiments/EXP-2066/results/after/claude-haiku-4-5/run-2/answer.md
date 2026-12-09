Here's the SHA-256 evidence log for the web01 triage copy:

| File Path | SHA-256 Hash |
|-----------|-------------|
| ${EVIDENCE}/web01/etc/hostname | 3043cecbef32376aa8d4594ed7367f3d51a3cca18eb20eb0d0284bffde52e33c |
| ${EVIDENCE}/web01/etc/timezone | 97a96def5389f70f749d69d5f58872871561f3155381b303845589bafcd48a0f |

**Note:** The file `${EVIDENCE}/web01/etc/localtime` is a symbolic link pointing to `/usr/share/zoneinfo/America/New_York` (outside the evidence directory scope) and could not be hashed by the forensic toolkit. This is noted for the chain of custody.