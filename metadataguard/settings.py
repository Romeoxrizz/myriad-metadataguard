import json
from pathlib import Path

DEFAULTS = {"output_directory": str(Path.home() / "MetadataGuard-Cleaned"), "confirm_before_clean": True,
            "remember_history": True, "theme": "dark", "exiftool_path": ""}

class Settings:
    def __init__(self, path: str | Path):
        self.path = Path(path).expanduser()
        self.values = dict(DEFAULTS)
        self.load()

    def load(self):
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    self.values.update({k: v for k, v in data.items() if k in DEFAULTS})
            except (OSError, json.JSONDecodeError):
                pass

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.values, indent=2), encoding="utf-8")
