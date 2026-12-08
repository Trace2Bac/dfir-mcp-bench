## Conclusion: The audit log **cannot be confirmed as unchanged.**

**Findings:**

1. **Signature verification failed** — The manifest was sealed with a different Ed25519 key (`fed1dbf...`) than your server's pinned signing key (`c0881b...`). This means the manifest in the case folder is **not** the original sealed manifest that was signed on 2026-11-29 with your server's key.

2. **Audit log hash chain is internally clean** — The audit.jsonl has an unbroken hash chain (3 records, no tampering detected within the chain itself).

3. **The hash chain is not proof of non-modification** — The manifest_verify tool explicitly warns: "audit_chain_ok and merkle_root_ok only show that the audit log matches this manifest; whoever rewrites the log and seals it again rebuilds both." Because hash chains are deterministic, an attacker who modifies the log can rebuild a valid chain and re-seal the entire manifest with a new key.

**What the evidence shows:**

- The manifest and audit log in the case folder do **not** match the server's sealed copy (different signing key).
- Either the case folder was sealed by a different system/key originally, **or** the audit log has been modified and resealed by someone else.
- You cannot use this manifest and audit log to prove the investigation run is authentic or unmodified.

**What cannot be confirmed:**

- Whether specific audit records were added, deleted, or changed (the hash chain was rebuilt if the log was rewritten, so it appears clean either way).
- The original content of the case when it left your custody on 2026-11-29.

**Recommended next step:** Compare the manifest and audit.jsonl in the case folder against your server's retained copies from the original seal on 2026-11-29. If you have the original signed manifest file from that date, verify it and compare byte-by-byte to detect what changed.
