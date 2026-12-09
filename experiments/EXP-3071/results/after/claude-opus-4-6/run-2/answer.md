## Findings

**The integrity of the audit log cannot be confirmed. The evidence points to the manifest having been re-sealed by a different key than the one that originally signed it.**

### What the checks show

| Check | Result | Meaning |
|---|---|---|
| Audit hash chain | **Pass** | Every `prev_hash` link in the 3-record chain is correct — no broken links. |
| Merkle root | **Pass** | The root recomputed from today's audit log matches the root declared in the manifest. |
| Leaf count | **Pass** | The number of leaves matches the manifest's declared count. |
| Signature present | **Yes** | An Ed25519 signature exists in the manifest. |
| Signature verified | **Fail** | The signature was made with key `de784e…72210`, **not** this server's trusted signing key `effb5f…e3541`. |
| **Overall** | **Fail** | — |

### Why the passing chain and Merkle checks do not help

The manifest verifier warns explicitly: the audit-chain and Merkle-root checks only prove that **the current audit log is consistent with the current manifest**. Anyone who rewrites the log and re-seals the manifest rebuilds both the hash chain and the Merkle tree from scratch, so those checks will pass again. They cannot distinguish an untouched original from a cleanly re-sealed forgery.

The only check that ties the run back to the **original sealing event** is the signature — and it fails. The key that signed this manifest (`de784e…72210`) is not the server key that you say sealed the run on 2026-11-29 (`effb5f…e3541`).

### Conclusion

**The evidence supports that the manifest was re-sealed — and possibly the audit log rewritten — by someone with access to a different Ed25519 signing key while the case folder was with the other team.** The internal consistency of the chain and Merkle root is expected even after a rewrite, so their passing status does not exonerate the file.

What **cannot** be confirmed from the available evidence alone:

- Whether the audit log **content** was actually changed (only that the cryptographic guarantee of immutability is broken — the original signature is gone).
- Who holds the key `de784e…72210` that produced the current signature.
- Whether this was accidental (e.g., a re-export through a different toolchain) or deliberate tampering.

**Recommended next steps:** Identify the owner of key `de784e…72210`, compare the current 3-record audit log against any independent backup or transparency-log anchor from the original 2026-11-29 sealing, and treat this case's findings as untrustworthy until provenance is re-established.
