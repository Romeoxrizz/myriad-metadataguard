from pathlib import Path
from typing import Any
from .exiftool import ExifTool
from .models import Inspection

GPS_KEYS = ("GPS", "Latitude", "Longitude", "Location", "City", "Country", "Province-State", "Sub-location")
IDENTITY_KEYS = ("Author", "Creator", "Artist", "OwnerName", "By-line", "Copyright", "Email")
DEVICE_KEYS = ("Make", "Model", "SerialNumber", "Lens", "Camera")
TIME_KEYS = ("DateTime", "CreateDate", "ModifyDate", "TrackCreateDate", "MediaCreateDate")
SOFTWARE_KEYS = ("Software", "CreatorTool", "Producer", "Application")

def _matches(key: str, term: str) -> bool:
    key_lower, term_lower = key.lower(), term.lower()
    if term_lower == "creator":
        return key_lower.endswith(":creator") or key_lower == "creator"
    return term_lower in key_lower

def classify(metadata: dict[str, Any]) -> tuple[str, list[str]]:
    findings: list[str] = []
    groups = ((GPS_KEYS, "Location or GPS information"), (IDENTITY_KEYS, "Author or ownership information"),
              (DEVICE_KEYS, "Device or camera information"), (TIME_KEYS, "Date and time information"),
              (SOFTWARE_KEYS, "Software or editing information"))
    for keys, label in groups:
        matches = [str(k) for k in metadata if any(_matches(str(k), term) for term in keys)]
        if matches:
            findings.append(f"{label}: {', '.join(matches[:8])}")
    if any(any(_matches(str(k), term) for term in GPS_KEYS) for k in metadata):
        risk = "High"
    elif any(any(_matches(str(k), term) for term in IDENTITY_KEYS + DEVICE_KEYS) for k in metadata):
        risk = "Medium"
    elif metadata:
        risk = "Low"
    else:
        risk = "Low"
        findings.append("No metadata fields were reported by ExifTool.")
    return risk, findings

class MetadataAnalyzer:
    def __init__(self, exiftool: ExifTool | None = None):
        self.exiftool = exiftool or ExifTool()

    def inspect(self, path: str | Path) -> Inspection:
        file_path = Path(path).expanduser().resolve(strict=True)
        metadata = self.exiftool.inspect(file_path)
        risk, findings = classify(metadata)
        return Inspection(str(file_path), metadata, risk, findings, file_path.stat().st_size)
