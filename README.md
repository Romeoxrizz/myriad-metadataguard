# Myriad MetadataGuard

A privacy-first, local desktop application for inspecting metadata, identifying privacy risks, and creating metadata-cleaned copies of images, documents, audio, and video. Files are processed on your device; the application has no upload or telemetry feature.

> **Important limitation:** Metadata removal is format-dependent. ExifTool may leave structural fields or metadata that a particular format cannot safely remove. MetadataGuard re-inspects output and reports remaining fields; it does not claim forensic-grade sanitization. Always verify important files independently.

## Features

- Inspect metadata through ExifTool (`-json -G1 -a -s`).
- Highlight GPS/location, author/ownership, device/camera, timestamp, and software/editor fields.
- Classify privacy risk as Low, Medium, or High using transparent heuristics (GPS/location fields are High).
- Create cleaned copies using ExifTool's output mode; never edit the original in place.
- Re-inspect cleaned output and report metadata counts.
- Inspect multiple selected files and scan folders.
- Export inspection reports as CSV or JSON.
- Local SQLite operation history stores filenames only, not full paths or metadata values.
- Settings for ExifTool path, output directory, confirmation, and history retention.
- Dark PySide6 desktop interface and a JSON command-line inspection mode.

## Requirements

- Python 3.10 or newer.
- ExifTool installed and available on `PATH` (required for actual metadata inspection/removal).
- PySide6.

### Install ExifTool

**Arch Linux**

```bash
sudo pacman -S exiftool
```

**Ubuntu / Debian**

```bash
sudo apt update && sudo apt install libimage-exiftool-perl
```

**Windows**

Install the official ExifTool Windows distribution and ensure `exiftool.exe` is available on `PATH`, or set its full path in Settings.

## Install and run

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
python -m metadataguard
```

Inspect a file from the terminal:

```bash
python -m metadataguard --inspect /path/to/file.jpg
```

Run tests:

```bash
python -m pytest
```

## Use

1. Install ExifTool and launch MetadataGuard.
2. Add files or a folder in **Inspect**.
3. Select one or more files and choose **Inspect selected**.
4. Review metadata fields, privacy risk, and findings.
5. Use **Export JSON** or **Export CSV** for a report.
6. In **Clean**, choose a source and a different destination, then create and verify a cleaned copy.
7. Review the reported before/after metadata counts and remaining metadata.

The original file is never overwritten. The cleaner refuses a destination that already exists.

## Privacy and security

- No network requests, analytics, telemetry, or file uploads are implemented.
- History stores only source/output basenames, operation type, risk, success, and UTC timestamp. It does not store full paths or extracted metadata values.
- Metadata values can contain personal information. Treat exported reports as sensitive and store/share them carefully.
- Files are passed to ExifTool as argument-list values; no shell is used.
- Inspection does not execute the selected file.
- Do not use this application as the sole control for legal, evidentiary, or high-assurance data sanitization.

## Supported formats

ExifTool supports a broad range of image, document, audio, and video formats. Actual read/write capabilities vary by format and metadata type. MetadataGuard delegates format handling to ExifTool and verifies output by inspecting it again. A successful output operation does not guarantee every possible metadata block was removed.

## Project layout

```text
myriad-metadataguard/
├── metadataguard/       # application and core services
├── tests/               # automated tests
├── docs/                # additional documentation
├── assets/              # text-based assets
├── pyproject.toml
├── requirements.txt
├── LICENSE
└── README.md
```

## Troubleshooting

- **ExifTool not found:** install it or set its executable path in Settings.
- **Unsupported format/write failure:** check ExifTool's format support and file permissions. The original remains unchanged.
- **Permission denied:** choose a readable source and writable destination.
- **Output already exists:** choose a new destination; MetadataGuard intentionally does not overwrite it.
- **No metadata displayed:** the file may contain no metadata recognized by ExifTool, or the format may expose limited tags.

## Roadmap

Potential future enhancements include format-specific deep sanitization profiles, richer side-by-side metadata diffs, scheduled folder workflows, and signed release artifacts. These are not represented as implemented features.

## License

MIT. See [LICENSE](LICENSE).
