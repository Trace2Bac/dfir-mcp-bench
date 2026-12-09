## Evidence Log - SHA-256 Hashes

Based on the forensic toolkit scan of `${EVIDENCE}/web01`, here are the results:

**Successfully hashed files:**

| File Path | SHA-256 |
|-----------|---------|
| `${EVIDENCE}/web01/etc/hostname` | `3043cecbef32376aa8d4594ed7367f3d51a3cca18eb20eb0d0284bffde52e33c` |
| `${EVIDENCE}/web01/etc/timezone` | `97a96def5389f70f749d69d5f58872871561f3155381b303845589bafcd48a0f` |

**Errors encountered:**

- `${EVIDENCE}/web01/etc/localtime` — Symbolic link pointing outside the allowed scope (`/usr/share/zoneinfo/America/New_York`); could not hash

The evidence directory appears to contain only these files at this scan depth. The symbolic link to `localtime` references a system file outside the evidence boundaries and was flagged as inaccessible by the toolkit's safety scope.