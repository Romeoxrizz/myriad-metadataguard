from metadataguard.cleaner import MetadataCleaner


def test_cleaner_refuses_overwrite(tmp_path):
    src = tmp_path / "source.jpg"; src.write_bytes(b"source")
    result = MetadataCleaner().clean(src, src)
    assert not result.success
    assert src.read_bytes() == b"source"


def test_cleaner_refuses_existing_destination(tmp_path):
    src = tmp_path / "source.jpg"; src.write_bytes(b"source")
    dst = tmp_path / "clean.jpg"; dst.write_bytes(b"existing")
    result = MetadataCleaner().clean(src, dst)
    assert not result.success
    assert dst.read_bytes() == b"existing"
