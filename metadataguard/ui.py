import json
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QListWidget, QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox, QSplitter, QTextEdit,
    QTabWidget, QLineEdit, QCheckBox, QFormLayout, QComboBox, QHeaderView)
from .analyzer import MetadataAnalyzer
from .cleaner import MetadataCleaner
from .exiftool import ExifTool
from .history import HistoryStore
from .reports import export_csv, export_json
from .settings import Settings

APP_STYLE = """
QWidget { background:#101522; color:#e7ebf5; font-family:'Inter','Segoe UI',sans-serif; font-size:13px; }
QMainWindow { background:#0c111c; }
QLabel#brand { color:#8eb5ff; font-size:22px; font-weight:700; }
QPushButton { background:#263653; border:1px solid #3a5278; border-radius:7px; padding:9px 13px; }
QPushButton:hover { background:#344b70; }
QPushButton:disabled { color:#788397; background:#1b2434; }
QListWidget,QTableWidget,QTextEdit,QLineEdit,QComboBox { background:#151e2e; border:1px solid #2c3a52; border-radius:6px; padding:6px; }
QHeaderView::section { background:#202d43; padding:7px; border:0; }
QTabWidget::pane { border:1px solid #293850; }
QTabBar::tab { background:#182337; padding:10px 16px; }
QTabBar::tab:selected { background:#2b4265; }
"""

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Myriad MetadataGuard")
        self.resize(1120, 720)
        base = Path.home() / ".local" / "share" / "myriad-metadataguard"
        self.settings = Settings(base / "settings.json")
        tool = self.settings.values.get("exiftool_path") or None
        self.tool = ExifTool(tool)
        self.analyzer = MetadataAnalyzer(self.tool)
        self.cleaner = MetadataCleaner(self.tool)
        self.history = HistoryStore(base / "history.sqlite3")
        self.inspections = {}
        root = QWidget(); layout = QVBoxLayout(root)
        brand = QLabel("MYRIAD  /  METADATAGUARD"); brand.setObjectName("brand")
        subtitle = QLabel("Local metadata intelligence · Your files stay on your device")
        layout.addWidget(brand); layout.addWidget(subtitle)
        self.tabs = QTabWidget(); layout.addWidget(self.tabs)
        self._build_inspect_tab(); self._build_clean_tab(); self._build_history_tab(); self._build_settings_tab()
        self.setCentralWidget(root); self.setStyleSheet(APP_STYLE)
        self.statusBar().showMessage(self._tool_status())

    def _tool_status(self):
        return "ExifTool detected — ready" if self.tool.available else "ExifTool not found — install it to inspect or clean files"

    def _build_inspect_tab(self):
        tab = QWidget(); lay = QVBoxLayout(tab)
        actions = QHBoxLayout()
        add = QPushButton("Add files"); add.clicked.connect(self.add_files)
        folder = QPushButton("Add folder"); folder.clicked.connect(self.add_folder)
        inspect = QPushButton("Inspect selected"); inspect.clicked.connect(self.inspect_selected)
        expj = QPushButton("Export JSON"); expj.clicked.connect(lambda: self.export_report("json"))
        expc = QPushButton("Export CSV"); expc.clicked.connect(lambda: self.export_report("csv"))
        for b in (add, folder, inspect, expj, expc): actions.addWidget(b)
        lay.addLayout(actions)
        split = QSplitter(Qt.Horizontal)
        self.file_list = QListWidget(); self.file_list.setMinimumWidth(300)
        self.file_list.currentTextChanged.connect(self.show_inspection)
        split.addWidget(self.file_list)
        right = QWidget(); rlay = QVBoxLayout(right)
        self.summary = QLabel("Select a file and choose Inspect selected.")
        self.metadata_table = QTableWidget(0, 2); self.metadata_table.setHorizontalHeaderLabels(["Tag", "Value"])
        self.metadata_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.findings = QTextEdit(); self.findings.setReadOnly(True); self.findings.setMaximumHeight(125)
        rlay.addWidget(self.summary); rlay.addWidget(self.metadata_table); rlay.addWidget(QLabel("Privacy findings")); rlay.addWidget(self.findings)
        split.addWidget(right); lay.addWidget(split)
        self.tabs.addTab(tab, "Inspect")

    def _build_clean_tab(self):
        tab = QWidget(); lay = QVBoxLayout(tab)
        lay.addWidget(QLabel("Create metadata-cleaned copies. Originals are never modified."))
        self.clean_source = QLineEdit(); self.clean_source.setPlaceholderText("Choose a source file…")
        browse = QPushButton("Browse source"); browse.clicked.connect(self.choose_clean_source)
        self.clean_dest = QLineEdit(); self.clean_dest.setPlaceholderText("Choose destination file…")
        out = QPushButton("Choose output"); out.clicked.connect(self.choose_clean_dest)
        row1=QHBoxLayout(); row1.addWidget(self.clean_source); row1.addWidget(browse)
        row2=QHBoxLayout(); row2.addWidget(self.clean_dest); row2.addWidget(out)
        lay.addLayout(row1); lay.addLayout(row2)
        self.confirm_clean = QCheckBox("Confirm before cleaning"); self.confirm_clean.setChecked(bool(self.settings.values["confirm_before_clean"]))
        lay.addWidget(self.confirm_clean)
        run = QPushButton("Clean metadata and verify output"); run.clicked.connect(self.run_clean); lay.addWidget(run)
        batch = QPushButton("Batch clean all files in Inspect list"); batch.clicked.connect(self.run_batch_clean); lay.addWidget(batch)
        self.clean_result = QTextEdit(); self.clean_result.setReadOnly(True); lay.addWidget(self.clean_result)
        self.tabs.addTab(tab, "Clean")

    def _build_history_tab(self):
        tab=QWidget(); lay=QVBoxLayout(tab)
        row=QHBoxLayout(); refresh=QPushButton("Refresh"); refresh.clicked.connect(self.refresh_history)
        clear=QPushButton("Clear history"); clear.clicked.connect(self.clear_history); row.addWidget(refresh); row.addWidget(clear); lay.addLayout(row)
        self.history_table=QTableWidget(0,6); self.history_table.setHorizontalHeaderLabels(["Date (UTC)","File","Operation","Risk","Success","Output"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); lay.addWidget(self.history_table)
        self.tabs.addTab(tab,"History"); self.refresh_history()

    def _build_settings_tab(self):
        tab=QWidget(); form=QFormLayout(tab)
        self.output_dir=QLineEdit(str(self.settings.values["output_directory"]))
        choose=QPushButton("Browse"); choose.clicked.connect(self.choose_output_dir)
        wrap=QHBoxLayout(); wrap.addWidget(self.output_dir); wrap.addWidget(choose)
        container=QWidget(); container.setLayout(wrap); form.addRow("Default output directory",container)
        self.exif_path=QLineEdit(str(self.settings.values.get("exiftool_path", ""))); self.exif_path.setPlaceholderText("Leave blank to use PATH")
        form.addRow("ExifTool executable",self.exif_path)
        self.remember=QCheckBox("Record operation history (filenames only)"); self.remember.setChecked(bool(self.settings.values["remember_history"]))
        form.addRow("Privacy",self.remember)
        self.theme=QComboBox(); self.theme.addItems(["dark"]); form.addRow("Theme",self.theme)
        save=QPushButton("Save settings"); save.clicked.connect(self.save_settings); form.addRow(save)
        self.tabs.addTab(tab,"Settings")

    def add_files(self):
        files,_=QFileDialog.getOpenFileNames(self,"Select files")
        self._add_paths(files)

    def add_folder(self):
        folder=QFileDialog.getExistingDirectory(self,"Select folder")
        if folder:
            paths=[]
            for p in Path(folder).rglob("*"):
                if p.is_file() and not p.is_symlink(): paths.append(str(p))
            self._add_paths(paths)

    def _add_paths(self, paths):
        existing={self.file_list.item(i).text() for i in range(self.file_list.count())}
        for path in paths:
            resolved=str(Path(path).expanduser().resolve())
            if resolved not in existing: self.file_list.addItem(resolved)

    def inspect_selected(self):
        selected=[x.text() for x in self.file_list.selectedItems()]
        if not selected and self.file_list.count(): selected=[self.file_list.item(0).text()]
        if not selected: return self._error("Add or select a file first.")
        for path in selected:
            try:
                result=self.analyzer.inspect(path); self.inspections[path]=result
                if self.settings.values["remember_history"]: self.history.add(path,"inspect",result.risk,True)
            except Exception as exc:
                if self.settings.values["remember_history"]: self.history.add(path,"inspect",None,False)
                self._error(f"Could not inspect {Path(path).name}: {exc}")
        self.show_inspection(selected[0]); self.refresh_history()

    def show_inspection(self,path):
        result=self.inspections.get(path)
        if not result: return
        self.summary.setText(f"{Path(path).name}   ·   Risk: {result.risk}   ·   {len(result.metadata)} metadata fields   ·   {result.size_bytes:,} bytes")
        self.metadata_table.setRowCount(0)
        for key,value in result.metadata.items():
            row=self.metadata_table.rowCount(); self.metadata_table.insertRow(row)
            self.metadata_table.setItem(row,0,QTableWidgetItem(str(key)))
            self.metadata_table.setItem(row,1,QTableWidgetItem(json.dumps(value,ensure_ascii=False) if isinstance(value,(dict,list)) else str(value)))
        self.findings.setPlainText("\n".join(result.findings) or "No notable privacy fields detected.")

    def choose_clean_source(self):
        path,_=QFileDialog.getOpenFileName(self,"Choose source file")
        if path:
            self.clean_source.setText(path)
            p=Path(path); self.clean_dest.setText(str(p.parent / f"{p.stem}_cleaned{p.suffix}"))

    def choose_clean_dest(self):
        path,_=QFileDialog.getSaveFileName(self,"Choose cleaned output",self.clean_dest.text())
        if path: self.clean_dest.setText(path)

    def run_clean(self):
        src,dst=self.clean_source.text().strip(),self.clean_dest.text().strip()
        if not src or not dst: return self._error("Choose both a source and an output destination.")
        if self.confirm_clean.isChecked():
            answer=QMessageBox.question(self,"Confirm metadata removal",f"Create a cleaned copy of:\n{src}\n\nOutput:\n{dst}\n\nThe original will not be changed.")
            if answer != QMessageBox.Yes: return
        try:
            before = self.analyzer.inspect(src)
        except Exception as exc:
            return self._error(f"Could not inspect source before cleaning: {exc}")
        result=self.cleaner.clean(src,dst)
        comparison = ""
        if result.success:
            try:
                after = self.analyzer.inspect(dst)
                removed = sorted(set(before.metadata) - set(after.metadata))
                remaining = sorted(after.metadata)
                comparison = "\n\nBEFORE / AFTER COMPARISON\nRemoved tags: " + (", ".join(removed) if removed else "None detected")
                comparison += "\nRemaining tags: " + (", ".join(remaining) if remaining else "None reported by ExifTool")
            except Exception as exc:
                comparison = f"\n\nComparison could not be completed: {exc}"
        self.clean_result.setPlainText(f"Success: {result.success}\n{result.message}\nMetadata fields before: {result.before_count}\nMetadata fields after: {result.after_count}\nOutput: {result.destination}{comparison}")
        if self.settings.values["remember_history"]: self.history.add(src,"clean",None,result.success,dst if result.success else None)
        self.refresh_history()
        if result.success:
            QMessageBox.information(self,"Cleaning complete","A cleaned copy was created and re-inspected. Review the result; metadata removal is format-dependent.")
        else: self._error(result.message)


    def run_batch_clean(self):
        sources=[self.file_list.item(i).text() for i in range(self.file_list.count())]
        if not sources: return self._error("Add files in the Inspect tab before batch cleaning.")
        out_dir=Path(self.output_dir.text().strip() or (Path.home()/"MetadataGuard-Cleaned"))
        if QMessageBox.question(self,"Confirm batch cleaning",f"Create cleaned copies of {len(sources)} file(s) in:\n{out_dir}\n\nOriginals will not be modified.") != QMessageBox.Yes:
            return
        out_dir.mkdir(parents=True,exist_ok=True)
        results=[]
        for source in sources:
            src=Path(source)
            destination=out_dir/f"{src.stem}_cleaned{src.suffix}"
            index=1
            while destination.exists():
                destination=out_dir/f"{src.stem}_cleaned_{index}{src.suffix}"; index+=1
            result=self.cleaner.clean(src,destination)
            results.append(f"{'SUCCESS' if result.success else 'FAILED'}  {src.name}: {result.message}")
            if self.settings.values["remember_history"]:
                self.history.add(str(src),"batch clean",None,result.success,str(destination) if result.success else None)
        self.clean_result.setPlainText("BATCH RESULTS\n\n"+"\n\n".join(results))
        self.refresh_history()

    def export_report(self,kind):
        items=list(self.inspections.values())
        if not items: return self._error("Inspect at least one file before exporting a report.")
        filt="JSON (*.json)" if kind=="json" else "CSV (*.csv)"
        path,_=QFileDialog.getSaveFileName(self,"Export report",f"metadataguard-report.{kind}",filt)
        if not path:return
        try: (export_json if kind=="json" else export_csv)(items,path)
        except Exception as exc:return self._error(str(exc))
        self.statusBar().showMessage(f"Report saved: {path}",5000)

    def refresh_history(self):
        if not hasattr(self,"history_table"): return
        rows=self.history.recent(); self.history_table.setRowCount(len(rows))
        for r,rowdata in enumerate(rows):
            for c,value in enumerate(rowdata): self.history_table.setItem(r,c,QTableWidgetItem(str(value if value is not None else "")))

    def clear_history(self):
        if QMessageBox.question(self,"Clear history","Delete all local operation history?") == QMessageBox.Yes:
            self.history.clear(); self.refresh_history()

    def choose_output_dir(self):
        path=QFileDialog.getExistingDirectory(self,"Choose default output directory")
        if path:self.output_dir.setText(path)

    def save_settings(self):
        self.settings.values.update({"output_directory":self.output_dir.text().strip(),"confirm_before_clean":self.confirm_clean.isChecked(),
            "remember_history":self.remember.isChecked(),"theme":self.theme.currentText(),"exiftool_path":self.exif_path.text().strip()})
        try:
            self.settings.save(); self.tool=ExifTool(self.settings.values["exiftool_path"] or None)
            self.analyzer=MetadataAnalyzer(self.tool); self.cleaner=MetadataCleaner(self.tool)
            self.statusBar().showMessage("Settings saved. "+self._tool_status(),5000)
        except Exception as exc:self._error(str(exc))

    def _error(self,message): QMessageBox.warning(self,"MetadataGuard",message)
