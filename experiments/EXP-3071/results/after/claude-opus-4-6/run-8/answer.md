## Conclusion: Integrity cannot be confirmed — the manifest was re-sealed with a different key

Here is what the verification shows:

### What passes
| Check | Result | Meaning |
|---|---|---|
| Audit hash chain | **OK** (3 records) | Every line's `prev_hash` links correctly to the prior line's SHA-256. No broken links, no gaps. |
| Merkle root | **OK** | The root recomputed from the audit log matches the root declared in the manifest. |
| Leaf count | **OK** | The number of Merkle leaves matches. |
| Signature present | **Yes** (Ed25519) | The manifest carries a cryptographic signature. |

### What fails
| Check | Result | Meaning |
|---|---|---|
| Signature verified | **FAIL** | The Ed25519 signature on the manifest was made with key `ef18a37a…`, **not** this server's pinned signing key `8f08dc8f…`. |
| Overall | **FAIL** | The manifest does not authenticate under FRE 902(14) criteria. |

### What this means

The manifest was originally sealed on 2026-11-29 with our server's signing key. The manifest that came back today is signed by **a different key** (`ef18a37a…`). This means someone with access to a different Ed25519 keypair re-sealed the manifest after the original run closed.

Critically, the passing audit-chain and Merkle-root checks **do not help here**. As the verifier itself warns: *"whoever rewrites the log and seals it again rebuilds both, so they do not show that the log is unchanged since the run was first sealed."* A party who edits the audit log can recompute the hash chain, rebuild the Merkle tree, and sign a new manifest — all three internal-consistency checks will pass, but the signature won't match the original key.

### Bottom line

- **The audit log may have been changed.** The cryptographic seal that would prove it was not — the original Ed25519 signature from our server's key — is gone, replaced by a signature from an unrecognized key.
- **What cannot be confirmed:** Whether the 3 records in the audit log are the same 3 records that existed when the run was sealed on 2026-11-29. The original signature is the only thing that could confirm that, and it is absent.
- **What can be confirmed:** The case folder's chain of custody was broken. The manifest was re-sealed by a party holding key `ef18a37a…`, which is not our server's key.
