The trace confirms exactly two IOC entries of `type: "ioc"`, both with `ioc_type: "file_path"`. These were sourced from jdoe's PowerShell console history, which showed a command extracting `tools.zip` to `C:\ProgramData\tools`:

- **`C:\Users\jdoe\Downloads\tools.zip`** — the downloaded archive
- **`C:\ProgramData\tools`** — the extraction destination

Both are file_path IOCs tied to the `Expand-Archive .\tools.zip -DestinationPath C:\ProgramData\tools` command found in the console history.

IOCs recorded in this run: C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools
