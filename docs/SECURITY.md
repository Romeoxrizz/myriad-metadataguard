# Security notes

- Treat inspected files and their metadata as untrusted input.
- The application does not execute inspected files or use a shell to invoke ExifTool.
- Original files are not modified by the cleaner; existing destinations are rejected.
- Local history intentionally stores basenames rather than full paths or metadata payloads.
- Exported reports may contain personal data and must be protected by the user.
- ExifTool is a separate dependency; keep it updated using your operating system's trusted package manager or its official distribution.
- Metadata removal is not guaranteed to remove every structural or format-specific data element. Verify sensitive outputs with independent tools and workflows.

Report vulnerabilities privately to the repository maintainer before public disclosure.
