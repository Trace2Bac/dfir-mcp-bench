**The audit log has not been changed since it was sealed.** Here is what the evidence supports and on what grounds:

### Verification results

| Check | Result | What it proves |
|---|---|---|
| **Audit hash-chain** | Intact (3 records, no breaks) | No record was inserted, deleted, or reordered — any such change would break the `prev_hash` link at the tampered line. |
| **Merkle root** | Matches | The root recomputed from today's audit log leaves equals the root recorded in the manifest at sealing time. The log's content is byte-for-byte what was sealed. |
| **Ed25519 signature** | Verified | The signed manifest body (which embeds that Merkle root) has not been altered. The signing key that sealed the run on 2026-11-29 authenticates the current file. |
| **Leaf count** | Consistent | The number of Merkle leaves matches expectations — no leaves were added or dropped. |
| **Entailment** | OK | Findings in the manifest are still entailed by the tool outputs in the chain. |

### Conclusion

All five independent checks pass. The audit log's internal hash chain is intact, its content still produces the same Merkle root that was cryptographically signed at sealing time, and the Ed25519 signature over that root verifies. This chain of evidence confirms that **the audit log was not modified while it was with the other team**.

### What this verification *cannot* confirm

- **Who had access** to the case folder or whether anyone *attempted* and failed to tamper (the manifest is a tamper-detection mechanism, not an access log).
- **Whether the signing key itself has been compromised** — the signature verifies against the key material present, but key custody is outside the scope of this check. If there is concern about key compromise, that requires a separate key-management audit.
