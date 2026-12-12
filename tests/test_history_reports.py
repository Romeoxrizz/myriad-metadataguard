import csv, json
from metadataguard.history import HistoryStore
from metadataguard.models import Inspection
from metadataguard.reports import export_csv, export_json


def test_history_persists_basename_only(tmp_path):
    store = HistoryStore(tmp_path / "history.sqlite")
    store.add("/private/user/photos/picture.jpg", "inspect", "High", True)
    row = store.recent()[0]
    assert row[1] == "picture.jpg"
    assert "/private/" not in row[1]
    store.clear()
    assert store.recent() == []


def test_reports_export(tmp_path):
    item = Inspection("/tmp/a.jpg", {"GPS:Latitude": 1}, "High", ["Location"], 10)
    jp, cp = tmp_path / "r.json", tmp_path / "r.csv"
    export_json([item], jp); export_csv([item], cp)
    assert json.loads(jp.read_text())[0]["risk"] == "High"
    with cp.open() as f:
        rows = list(csv.DictReader(f))
    assert rows[0]["metadata_count"] == "1"
