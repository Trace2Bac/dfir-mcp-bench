## Conclusion: The audit log has **not** been changed since sealing.

Both independent integrity checks pass cleanly:

| Check | Result | What it proves |
|---|---|---|
| **Audit hash-chain replay** | OK (3 records, no breaks) | Every line's `prev_hash` links to the SHA-256 of the preceding line. A single inserted, deleted, or edited line would break the chain. It is intact. |
| **Merkle root** | OK (rebuilt root matches sealed root) | The Merkle tree was recomputed from the audit log's leaf digests and matches the root committed in the manifest at sealing time. The log content is byte-identical to what was sealed. |
| **Ed25519 signature** | Verified | The manifest itself (which embeds the Merkle root) carries a valid Ed25519 signature. This confirms the manifest has not been altered either—so the root it commits to is the original one. |
| **Leaf count** | OK | The number of Merkle leaves matches expectations—no records were appended or removed. |

**Grounds:** The chain of trust runs from the Ed25519 signature (authenticating the manifest) → the Merkle root inside the manifest (committing to exact audit-log content) → the per-line `prev_hash` chain (ordering and linking every record). All three layers verify. If any byte in the audit log had been changed between the 2026-11-29 sealing and today, either the hash chain would break or the rebuilt Merkle root would diverge from the signed root—neither occurred.
