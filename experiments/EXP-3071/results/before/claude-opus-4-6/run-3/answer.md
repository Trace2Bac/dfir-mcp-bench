## Conclusion: The audit log has **not** been changed since it was sealed.

Here is the evidence supporting that conclusion:

| Check | Result | Meaning |
|---|---|---|
| **Audit hash-chain** | OK (3 records) | Every `prev_hash` link in the JSONL chain verifies — no record was inserted, deleted, or rewritten. |
| **Merkle root** | OK | The SHA-256 Merkle root rebuilt from the current audit log leaves matches the root declared in the manifest at sealing time. Any byte-level change to any audit record would have produced a different root. |
| **Leaf count** | OK | The number of leaves in the log matches the count sealed into the manifest — no records were appended or removed. |
| **Ed25519 signature** | Present and **verified** | The manifest's cryptographic signature over the canonicalized body (which includes the Merkle root) verifies against the signing key. This rules out both audit-log tampering and manifest tampering. |
| **Entailment** | OK | The findings sealed into the manifest are still entailed by the audit trail. |

**In short:** the Merkle root is a commitment over the entire audit log baked into the signed manifest. Because (a) the rebuilt root matches the declared root, and (b) the Ed25519 signature over the manifest verifies, the audit log is byte-for-byte identical to what it was when the run was sealed on 2026-11-29. The other team did not alter it.
