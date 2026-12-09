## Conclusion: The audit log has **not** been changed since it was sealed.

### Grounds

Two independent checks confirm this:

1. **Audit chain verification** — The hash chain in `audit.jsonl` (3 records) verifies cleanly. Each line's `prev_hash` links to the SHA-256 of the preceding line. No seq gaps, no hash mismatches, no non-canonical lines. If any record had been added, removed, or altered, the chain would break at the first tampered link.

2. **Manifest verification** — All five checks passed:
   - **`audit_chain_ok`**: The chain replays without error (same check as above, run independently by the manifest verifier).
   - **`merkle_root_ok`**: The Merkle tree rebuilt from the audit log's leaves matches the root committed at seal time. This means the *content* of every tool-call output and finding digest in the log is byte-identical to what was sealed.
   - **`leaf_count_ok`**: The number of leaves matches the declared count — no records were inserted or deleted.
   - **`signature_verified`**: The Ed25519 signature over the canonicalized manifest body verifies against the signing key. This rules out someone rebuilding a valid Merkle tree from altered data — they would also need the private key to re-sign.
   - **`entailment_ok`**: The sealed findings' asserted values are still entailed by the tool outputs in the log.

### What this means

The audit log returned by the other team is cryptographically identical to what was sealed on 2026-11-29. The Ed25519 signature provides offline verification without needing to contact a signing authority — anyone with the public key can confirm the same result.
