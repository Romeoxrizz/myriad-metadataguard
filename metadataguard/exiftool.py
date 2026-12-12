"""Safe ExifTool adapter. Files are passed as argument-list values, never shell text."""
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

class ExifToolError(RuntimeError):
    pass

class ExifTool:
    def __init__(self, executable: str | None = None, timeout: int = 120):
        self.executable = executable or shutil.which("exiftool")
        self.timeout = timeout

    @property
    def available(self) -> bool:
        return bool(self.executable)

    def _run(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        if not self.executable:
            raise ExifToolError("ExifTool was not found. Install it and ensure 'exiftool' is on PATH.")
        try:
            result = subprocess.run(
                [self.executable, "-charset", "filename=UTF8", *args],
                capture_output=True, text=True, timeout=self.timeout, check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise ExifToolError(f"ExifTool timed out after {self.timeout} seconds") from exc
        except OSError as exc:
            raise ExifToolError(f"Could not start ExifTool: {exc}") from exc
        if result.returncode != 0:
            raise ExifToolError((result.stderr or result.stdout or "ExifTool failed").strip())
        return result

    def inspect(self, path: str | Path) -> dict[str, Any]:
        file_path = Path(path).expanduser().resolve(strict=True)
        if not file_path.is_file():
            raise ExifToolError("The selected path is not a regular file")
        result = self._run(["-json", "-G1", "-a", "-s", str(file_path)])
        try:
            payload = json.loads(result.stdout)
            return payload[0] if payload else {}
        except (json.JSONDecodeError, IndexError, TypeError) as exc:
            raise ExifToolError("ExifTool returned invalid JSON metadata") from exc

    def remove_all(self, source: str | Path, destination: str | Path) -> None:
        src = Path(source).expanduser().resolve(strict=True)
        dst = Path(destination).expanduser().resolve()
        if not src.is_file():
            raise ExifToolError("Source is not a regular file")
        if src == dst:
            raise ExifToolError("Refusing to overwrite the original file")
        if dst.exists():
            raise ExifToolError("Destination already exists; choose a different output name")
        dst.parent.mkdir(parents=True, exist_ok=True)
        # ExifTool writes the output to the exact destination; -o avoids in-place edits.
        self._run(["-all=", "-o", str(dst), str(src)])
        if not dst.is_file() or dst.stat().st_size == 0:
            try:
                dst.unlink(missing_ok=True)
            finally:
                raise ExifToolError("ExifTool did not produce a valid output file")
