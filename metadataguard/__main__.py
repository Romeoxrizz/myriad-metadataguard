import argparse
import os
from pathlib import Path
from PySide6.QtWidgets import QApplication
from .ui import MainWindow

def main():
    parser = argparse.ArgumentParser(description="Myriad MetadataGuard")
    parser.add_argument("--inspect", metavar="FILE", help="Print metadata inspection as JSON")
    args = parser.parse_args()
    if args.inspect:
        from .analyzer import MetadataAnalyzer
        import json
        print(json.dumps(MetadataAnalyzer().inspect(args.inspect).to_dict(), indent=2, ensure_ascii=False))
        return
    app = QApplication([])
    app.setApplicationName("Myriad MetadataGuard")
    window = MainWindow()
    window.show()
    raise SystemExit(app.exec())

if __name__ == "__main__":
    main()
