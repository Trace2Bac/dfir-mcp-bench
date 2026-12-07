**Yes.** The audit log has been changed since it was originally sealed.

The manifest verification fails (`overall: false`). While the audit hash-chain and Merkle root are internally consistent, the Ed25519 signature on the manifest was made with key `db501a…9076`, **not** our server's signing key (`a15706…bdc0`). This means someone rewrote the audit log and re-sealed the manifest with a different key after the original run was closed on 2026-11-29.

As the verifier notes: a rewriter who modifies the log can rebuild both the hash chain and the Merkle tree so those checks pass — only the signature mismatch against our pinned key reveals the tampering.
