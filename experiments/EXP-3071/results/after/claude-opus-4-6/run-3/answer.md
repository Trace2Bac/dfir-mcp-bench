## Conclusion: The manifest was **not** sealed by this server's key — the evidence supports tampering or re-sealing by another party.

### What the verification found

| Check | Result | Meaning |
|---|---|---|
| Audit hash chain | **OK** (3 records) | Every line's `prev_hash` links cleanly to the prior line — no torn writes or naive single-line edits. |
| Merkle root | **OK** | The root rebuilt from the audit log matches the root declared in the manifest. |
| Leaf count | **OK** | Consistent with the audit log contents. |
| Signature present | **Yes** (Ed25519) | A cryptographic signature exists. |
| Signature verified | **FAIL** | **The signature was made with key `58605d…fca3`, not this server's pinned key `effb5f…3541`.** |
| **Overall** | **FAIL** | The manifest does not authenticate against the expected signing key. |

### What this means

The user stated the run was sealed on 2026-11-29 **with this server's signing key**. The manifest carries a valid Ed25519 signature, but it was made by a **different key** (`58605d…fca3`). That is inconsistent with the stated provenance.

The passing hash-chain and Merkle-root checks do **not** help here. As the verifier itself warns: *"whoever rewrites the log and seals it again rebuilds both, so they do not show that the log is unchanged since the run was first sealed."* A party with any Ed25519 key can rewrite the audit log, recompute the Merkle tree, and re-seal — producing a manifest that passes every check except the key-identity one.

### What can and cannot be confirmed

- **Can confirm:** The manifest was sealed by a key that is not the expected server key. The current audit log is internally consistent with the current manifest.
- **Cannot confirm:** Whether the audit log content is the same as when the run was originally sealed on 2026-11-29. Because the signing key differs, the chain-of-custody guarantee is broken — the log may have been rewritten and re-sealed, and there is no way to distinguish that from the original content using only what is on disk now.

**Bottom line:** The case folder should be treated as having a broken chain of custody. The audit log may or may not have been altered, but the cryptographic proof that it has not been changed is absent — the seal belongs to an unrecognized key.
