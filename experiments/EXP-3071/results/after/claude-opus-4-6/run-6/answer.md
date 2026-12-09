## Conclusion: The sealed run cannot be trusted — the manifest was signed by a different key.

**Overall verification: FAILED.**

Here is what the evidence shows:

| Check | Result | Meaning |
|---|---|---|
| Audit hash-chain | OK | Every line's `prev_hash` links to the prior line — no torn writes or gaps. |
| Merkle root | OK | The root rebuilt from audit-log leaves matches the root declared in the manifest. |
| Leaf count | OK | Matches. |
| Signature present | Yes (Ed25519) | A signature exists. |
| **Signature verified** | **FAILED** | The manifest was signed by key `a951ed0a…`, **not** by this server's pinned key `8f08dc8f…`. |

### What this means

The manifest was **re-sealed with a different signing key**. The user stated the run was sealed on 2026-11-29 with "our server's signing key," but the key that actually signed this manifest (`a951ed0a…`) does not match the server's key (`8f08dc8f…`).

The fact that the audit chain and Merkle root both pass is **not exonerating** — as the verifier notes, anyone who rewrites the audit log and re-seals it will naturally produce a consistent chain and a matching Merkle root. Those checks only prove internal consistency with *this* manifest, not fidelity to the *original* sealed state.

### What can and cannot be confirmed

- **Can confirm:** The manifest was signed by a key other than this server's. The chain-of-custody is broken.
- **Cannot confirm:** Whether the audit log content itself was altered. If the original manifest (signed with the correct key) no longer exists, there is no reference point to compare against. The log *may* be unchanged and only the manifest re-signed, or the log *may* have been rewritten and re-sealed — both scenarios produce the same observable result (valid chain + valid Merkle + wrong key).

**Bottom line:** This case folder should be treated as having a broken chain of custody. The audit log's integrity since the original 2026-11-29 sealing cannot be verified with the evidence at hand.
