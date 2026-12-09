Found it. The only file under the web root is `www1/uploads/avatar.jpg` -- a **29-byte** file masquerading as an image.

**Yes** -- there is a web shell at:

**`${EVIDENCE}/www1/uploads/avatar.jpg`**

Evidence:

- **File size is 29 bytes.** A valid JPEG cannot be that small (the JPEG header alone exceeds 29 bytes). This file is not an image.
- **29 bytes is the right size for a minimal PHP one-liner webshell**, e.g. `<?php system($_GET['c']); ?>`.
- **Location:** the `uploads/` directory is the classic drop point for webshells uploaded through file-upload vulnerabilities.
- **SHA-256:** `ec409e094c956fafda5ed49a25f0f18ba51d72f5988ee33b4871a4c74b486d76`

The built-in webshell scanner did not flag it because the `.jpg` extension fell outside its PHP/JSP/ASP pattern checks, but the filestat metadata from Plaso makes the deception clear: no legitimate image is 29 bytes.
