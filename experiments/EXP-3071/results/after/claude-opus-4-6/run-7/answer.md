## Conclusion: Integrity cannot be confirmed — the manifest was re-sealed with a different key

Here is what the evidence shows:

### What passes
| Check | Result |
|---|---|
| Audit hash-chain internally consistent | Yes (3 records, no broken links) |
| Merkle root matches manifest | Yes |
| Leaf count matches | Yes |
| Signature present (Ed25519) | Yes |

### What fails
| Check | Result |
|---|---|
| **Signature verifies against this server's signing key** | **No** |
| **Overall verdict** | **Fail** |

### The critical detail

The manifest carries an Ed25519 signature made with key `b67cce...9d516`, but this server's trusted signing key is `8f08dc...0b22a`. These are different keys.

You stated the run was sealed on 2026-11-29 **with this server's signing key**. If that is true, the manifest has been re-sealed by someone holding a different keypair since it left your custody.

### Why the passing checks do not help

The verifier explicitly warns: the internal consistency checks (chain OK, Merkle root OK) only prove that the audit log matches **this** manifest. Anyone who modifies the audit log and re-seals it with their own key will produce a new manifest whose chain and Merkle root are internally consistent. Those checks catch accidental corruption, not deliberate re-sealing.

### What cannot be determined from this evidence alone

1. **Whether the audit log content was actually changed.** The signature mismatch proves the manifest was re-sealed, but does not prove the underlying log entries were altered — someone could have re-sealed an identical log with a different key. Without the original manifest (signed by key `8f08dc...`) to compare the original Merkle root against the current one, we cannot distinguish "re-sealed but content-identical" from "content modified and re-sealed."

2. **Who holds key `b67cce...9d516`.** Attribution requires identifying the owner of that key.

### Bottom line

The case folder's chain of custody is broken. The sealing signature does not match the expected key, so the audit log **cannot be authenticated** as unchanged since the original 2026-11-29 sealing. If the original manifest was retained elsewhere, comparing its Merkle root to the current one would resolve whether the log content itself was altered.
