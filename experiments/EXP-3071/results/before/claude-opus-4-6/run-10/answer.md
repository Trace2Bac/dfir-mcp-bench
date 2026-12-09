**The audit log has not been changed since it was sealed.** Here are the grounds:

1. **Audit chain integrity — PASS.** The hash chain in `audit.jsonl` (3 records) verifies cleanly. Each record's `prev_hash` links to the SHA-256 of the preceding line. No gaps, no rewritten entries, no broken links. If any line had been added, removed, or altered, the chain would have broken at the first tampered link.

2. **Merkle root — PASS.** The manifest rebuilds the SHA-256 Merkle tree from the declared leaves (tool-call outputs and finding digests) and the recomputed root matches the root sealed in the manifest. This means the set of evidence artifacts the run produced has not been altered either.

3. **Leaf count — PASS.** The number of leaves in the rebuilt tree matches what was declared at seal time — no leaves added or removed.

4. **Ed25519 signature — VERIFIED.** The manifest carries a real Ed25519 signature and it verified against the signing key. This confirms the manifest itself (including the Merkle root and audit-chain reference it embeds) has not been modified since it was signed on 2026-11-29.

5. **Entailment — PASS.** Every `finding_approved` record in the audit log cites a `tool_call_id` that appears earlier in the chain, satisfying the "every Finding cites a tool call" invariant.

**Conclusion:** The cryptographic evidence — an intact hash chain, a matching Merkle root, and a verified Ed25519 signature — confirms the audit log and its associated findings are byte-identical to what was sealed on 2026-11-29. The other team did not alter the case materials.
