from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

@dataclass
class Inspection:
    path: str
    metadata: dict[str, Any]
    risk: str
    findings: list[str]
    size_bytes: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class CleanResult:
    source: str
    destination: str
    success: bool
    message: str
    before_count: int = 0
    after_count: int = 0
