import csv, json
from pathlib import Path
from typing import Iterable
from .models import Inspection

def export_json(inspections: Iterable[Inspection], destination: str | Path):
    Path(destination).write_text(json.dumps([item.to_dict() for item in inspections], indent=2, ensure_ascii=False), encoding="utf-8")

def export_csv(inspections: Iterable[Inspection], destination: str | Path):
    with Path(destination).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["path", "risk", "size_bytes", "metadata_count", "findings"])
        writer.writeheader()
        for item in inspections:
            writer.writerow({"path": item.path, "risk": item.risk, "size_bytes": item.size_bytes,
                "metadata_count": len(item.metadata), "findings": " | ".join(item.findings)})
