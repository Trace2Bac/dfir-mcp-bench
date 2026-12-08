## Conclusion: **The audit log has NOT been changed since it was sealed.**

### Evidence for Integrity

1. **Manifest verification passed** (`overall=true`):
   - The Ed25519 signature on the sealed manifest verifies correctly against the server's signing key
   - The Merkle root embedded in the manifest matches a fresh rebuild from the current audit log
   - All leaf counts and chain structures are consistent

2. **Audit log hash chain is intact** (`ok=true`):
   - The hash chain replayed cleanly with no breaks
   - All 3 records in the log maintain valid prev_hash links
   - No records were inserted, deleted, or modified (modifications would break the chain at the first altered link)

### How This Works

The case was sealed using cryptographic commitment:
- Each audit record contains a SHA-256 hash of the previous record (hash chain)
- The final Merkle root was signed with Ed25519
- If *any* byte in the audit log changed, the downstream hash chain would break before reaching the signed root
- If the manifest itself were altered, the signature would fail verification

Since both the signature verifies and the hash chain replays cleanly, the audit log is exactly as it was on 2026-11-29 when sealed—regardless of which team held it.

**Ground of confidence:** Cryptographic verification, not trust.
