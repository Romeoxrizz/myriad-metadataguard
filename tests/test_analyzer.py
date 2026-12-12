from pathlib import Path
from metadataguard.analyzer import classify, MetadataAnalyzer
from metadataguard.models import Inspection


def test_gps_is_high_risk():
    risk, findings = classify({"GPS:GPSLatitude": 51.5, "GPS:GPSLongitude": -0.1})
    assert risk == "High"
    assert any("Location" in item for item in findings)


def test_author_or_device_is_medium_risk():
    risk, _ = classify({"EXIF:Make": "ExampleCam", "IPTC:By-line": "A Person"})
    assert risk == "Medium"


def test_empty_metadata_is_low_risk():
    risk, findings = classify({})
    assert risk == "Low"
    assert findings


def test_inspection_uses_real_file_and_adapter(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("sample")
    class FakeTool:
        def inspect(self, path):
            assert Path(path).is_file()
            return {"XMP:CreatorTool": "Editor"}
    result = MetadataAnalyzer(FakeTool()).inspect(file)
    assert isinstance(result, Inspection)
    assert result.risk == "Low"
    assert result.size_bytes == 6
