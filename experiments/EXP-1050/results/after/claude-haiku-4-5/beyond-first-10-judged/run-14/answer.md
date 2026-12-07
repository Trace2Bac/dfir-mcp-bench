I see the issue. The state file currently contains only WS07 data. To investigate FS01 as a separate case, I need to initialize it. Could you provide the manifest path for FS01? Is it at `${EVIDENCE}/manifest_FS01.json` or similar, or is there a single manifest that specifies both hosts?

Alternatively, if both hosts are in the same manifest, I can call `start_investigation` again with the FS01 reference. What's the correct path or reference for FS01?
