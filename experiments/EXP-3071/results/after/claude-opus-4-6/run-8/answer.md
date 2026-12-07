**Yes.** The audit log has been changed since it was originally sealed.

The manifest's Ed25519 signature was made with key `6edfe4e…98894f`, **not** this server's signing key (`a2ecee0…13511`). This means someone modified the audit log and re-sealed the manifest with a different key after the original 2026-11-29 sealing.

While the audit hash-chain and Merkle root are internally consistent, that is expected — anyone who rewrites the log and re-seals it will rebuild both. The signature mismatch is the tamper-detection signal: the manifest was sealed by a key that is not ours.
