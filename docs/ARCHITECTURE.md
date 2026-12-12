# Architecture

- `exiftool.py`: subprocess adapter; all invocations use argument arrays and bounded timeouts.
- `analyzer.py`: metadata retrieval and transparent privacy-risk heuristics.
- `cleaner.py`: creates a separate output, refuses overwrite, then re-inspects it.
- `history.py`: SQLite operation log with basename-only file references.
- `reports.py`: CSV and JSON report serialization.
- `settings.py`: local JSON settings with a fixed allowlist of keys.
- `ui.py`: PySide6 desktop interface.

The UI calls the same service layer exposed to tests. ExifTool is an external dependency and is not bundled in this repository.
