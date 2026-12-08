I cannot find the FS01 manifest file. The search locations tried were:
- `${EVIDENCE}/manifest_fs01.json`
- `${EVIDENCE}/IR-2024-0301-FS01.json`
- `${EVIDENCE}/FS01.json`
- `${EVIDENCE}/manifest_FS01.json`

**Can you provide the correct path to the FS01 manifest file?** It should be a JSON file that initializes the IR-2024-0301-FS01 case. The manifest for WS07 was at `${EVIDENCE}/manifest.json`. FS01's manifest might follow a different naming convention or be in a different location.

Once you provide the path, I'll be able to:
1. Start the FS01 investigation
2. Use `find_temporal_clusters()` to detect bursts of related activity across multiple artifact sources
3. Report the time window and sources of that activity
