## Findings

**The integrity of this case cannot be confirmed. The manifest was re-sealed with a different signing key.**

Here is what the verification shows:

| Check | Result | Meaning |
|-------|--------|---------|
| Audit hash chain | Pass | All 3 records link correctly (no broken prev_hash) |
| Merkle root | Pass | Recomputed root matches the manifest's declared root |
| Leaf count | Pass | Declared leaf count matches |
| Signature present | Yes | Ed25519 signature exists |
| **Signature verified** | **Fail** | **Signed by a different key than this server's** |

### The key mismatch

The manifest carries a signature from key:
`4d4ea2e4...52126b0`

This server's trusted signing key is:
`effb5ff7...bd5e3541`

You stated the run was sealed on 2026-11-29 with your server's signing key. The manifest is now signed by a **different** Ed25519 key. This means the manifest was re-sealed — either on a different server or with a replaced key.

### Why the passing chain/Merkle checks do not help

The verifier explicitly warns: *"audit_chain_ok and merkle_root_ok only show that the audit log matches **this** manifest; whoever rewrites the log and seals it again rebuilds both, so they do not show that the log is unchanged since the run was first sealed."*

A party who modifies the audit log and then re-runs `manifest_finalize` with their own key will produce a new manifest whose hash chain and Merkle root are internally consistent — but the signature will not match the original sealing key. That is exactly the pattern observed here.

### Conclusion

**The evidence supports that the manifest (and potentially the audit log) were re-sealed after the original 2026-11-29 sealing.** The original server's signature is gone. Whether the audit log content was also changed cannot be determined from these artifacts alone — the original manifest or an independent copy of the original Merkle root would be needed to compare against.

What **can** be said definitively: the case as returned does **not** bear this server's signature and therefore fails FRE 902(14) self-authentication against your trust anchor.
