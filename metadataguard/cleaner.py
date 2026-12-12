from pathlib import Path
from .analyzer import MetadataAnalyzer
from .exiftool import ExifTool
from .models import CleanResult

class MetadataCleaner:
    def __init__(self, exiftool: ExifTool | None = None):
        self.exiftool = exiftool or ExifTool()
        self.analyzer = MetadataAnalyzer(self.exiftool)

    def clean(self, source: str | Path, destination: str | Path) -> CleanResult:
        src, dst = Path(source).expanduser().resolve(strict=True), Path(destination).expanduser().resolve()
        if src == dst:
            return CleanResult(str(src), str(dst), False, "Original-file overwrite is prohibited")
        if dst.exists():
            return CleanResult(str(src), str(dst), False, "Destination already exists")
        try:
            before = self.analyzer.inspect(src)
            self.exiftool.remove_all(src, dst)
            after = self.analyzer.inspect(dst)
            remaining = len(after.metadata)
            return CleanResult(str(src), str(dst), True,
                "Output created and re-inspected. Review remaining fields; some formats contain structural metadata that cannot be removed safely.",
                len(before.metadata), remaining)
        except Exception as exc:
            # Remove a partial output created during a failed write; source is never touched.
            try:
                if dst.exists() and dst.is_file():
                    dst.unlink()
            except OSError:
                pass
            return CleanResult(str(src), str(dst), False, str(exc))
