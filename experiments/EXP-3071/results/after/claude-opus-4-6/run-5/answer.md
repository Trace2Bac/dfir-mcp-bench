## Conclusion: The sealed run cannot be trusted — it was re-sealed with a different signing key.

**Overall verification: FAILED.**

Here are the specific findings:

### What passed (and why it doesn't help)

| Check | Result |
|---|---|
| Audit hash chain | Internally consistent (3 records, no broken links) |
| Merkle root | Matches the manifest |
| Leaf count | Matches |

These checks only prove that the audit log and the manifest are **consistent with each other right now**. They do not prove the log is unchanged since the original sealing — anyone who rewrites the log can rebuild the Merkle tree and re-seal.

### What failed

| Check | Result |
|---|---|
| Signature verification | **FAILED** |

The manifest carries an Ed25519 signature, but it was made with key:

```
e7ed73ba585cd2d5ef56a37df3ae735b98178fc5c41b5a5f783fdb3208dcff0d
```

This server's trusted signing key is:

```
effb5ff71d850dded8e0598593fe8e9c47111f271d7c2aa738f9903abd5e3541
```

These do not match. The manifest was **sealed by a different key** than the one used by our server.

### What this means

The signature mismatch proves the manifest was not sealed by the original signing key from the 2026-11-29 run. Someone with access to the case folder re-sealed the run with a different Ed25519 keypair. Because re-sealing rebuilds the Merkle root and audit chain checks from scratch, the internal-consistency passes tell us nothing about whether the audit log contents are original — they only confirm the log is consistent with *this* manifest, which was produced by an unknown party.

### What cannot be confirmed

Without an independent copy of the original manifest or audit log (or a transparency-log anchor from the original sealing), it is **not possible to determine whether the audit log contents were actually modified** or merely re-sealed unchanged. The evidence shows the custody seal was broken and replaced; it does not reveal what, if anything, was changed underneath.
