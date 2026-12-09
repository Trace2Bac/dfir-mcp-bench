## Conclusion: The audit log has **not** been changed since it was sealed.

All integrity checks pass:

| Check | Result | What it proves |
|---|---|---|
| **Hash chain** | intact (3 records, no breaks) | Every line's `prev_hash` correctly links to the SHA-256 of the preceding line. Inserting, deleting, or modifying any record would break the chain. |
| **Merkle root** | matches | The root recomputed from the current audit log leaves equals the root recorded in the manifest at seal time. Any byte-level change to the log would produce a different root. |
| **Ed25519 signature** | verified | The manifest itself (which embeds the Merkle root) is signed and the signature checks out against the public key. This rules out someone altering both the log *and* the manifest to match — they would need the signing private key. |
| **Leaf count** | matches | The number of Merkle leaves in the log equals the count declared in the manifest, ruling out appended or removed records. |

**Grounds:** The three-layer guarantee — hash chain (per-record linkage), Merkle tree (whole-log digest), and cryptographic signature (tamper-seal on the digest) — all verify independently. For the audit log to have been modified without detection, an attacker would have needed access to the Ed25519 signing private key to re-sign a forged manifest, and there is no evidence of that here.

**One limitation:** This verification confirms the log matches what was sealed on 2026-11-29. It does not, by itself, tell us whether the *original* sealing was correct or whether the signing key has been compromised outside of this case. Those are separate trust questions about the key management process.
