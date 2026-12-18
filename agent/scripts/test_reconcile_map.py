"""pytest coverage for reconcile_map.py: read_manifest, staged_rows, main --refresh."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
RECONCILE = HERE.parent / "projects" / "MM" / "packs-host" / "reconcile_map.py"
SPEC = importlib.util.spec_from_file_location("reconcile_map", RECONCILE)
RM = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RM)


def test_read_manifest_basic(tmp_path):
    manifest = tmp_path / "map.txt"
    manifest.write_text("slug1 archive1.zip\nslug2 archive2.zip\n", encoding="utf-8")
    assert RM.read_manifest(manifest) == [("slug1", "archive1.zip"), ("slug2", "archive2.zip")]


def test_read_manifest_skips_comments_and_blank_lines(tmp_path):
    manifest = tmp_path / "map.txt"
    manifest.write_text("# comment\n\nslug1 archive1.zip\n", encoding="utf-8")
    assert RM.read_manifest(manifest) == [("slug1", "archive1.zip")]


def test_read_manifest_wrong_field_count(tmp_path):
    manifest = tmp_path / "map.txt"
    manifest.write_text("slug1 archive1.zip extra\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"map\.txt:1: expected exactly <slug> <archive\.zip>"):
        RM.read_manifest(manifest)


def test_read_manifest_duplicate_slug_or_archive(tmp_path):
    manifest = tmp_path / "map.txt"
    manifest.write_text("slug1 archive1.zip\nslug1 archive2.zip\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"map\.txt:2: duplicate slug or archive: slug1 archive2\.zip"):
        RM.read_manifest(manifest)


def test_read_manifest_unsafe_filename(tmp_path):
    manifest = tmp_path / "map.txt"
    manifest.write_text("slug1 ../archive.zip\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"map\.txt:1: unsafe archive filename: \.\./archive\.zip"):
        RM.read_manifest(manifest)


def test_staged_rows_valid(tmp_path):
    (tmp_path / "slug1-abcdef123456.zip").write_text("", encoding="utf-8")
    (tmp_path / "slug2-123456abcdef.zip").write_text("", encoding="utf-8")
    result = RM.staged_rows(tmp_path)
    assert result == [
        ("slug1", "slug1-abcdef123456.zip"),
        ("slug2", "slug2-123456abcdef.zip"),
    ]


def test_staged_rows_invalid_name(tmp_path):
    (tmp_path / "bad.zip").write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match=r"unexpected staged ZIP name \(expected <slug>-<12-hex>\.zip\): bad\.zip"):
        RM.staged_rows(tmp_path)


def test_main_refresh_writes_map_txt(tmp_path, monkeypatch, capsys):
    # Create staged ZIPs
    (tmp_path / "slug1-abcdef123456.zip").write_text("", encoding="utf-8")
    # monkeypatch ROOT to tmp_path
    monkeypatch.setattr(RM, "ROOT", tmp_path)
    # Run main with --refresh
    monkeypatch.setattr("sys.argv", ["reconcile_map.py", "--refresh", "--archive-dir", str(tmp_path)])
    RM.main()
    captured = capsys.readouterr()
    assert captured.out.strip() == "refreshed map.txt with 1 staged archives"
    # Verify map.txt was written
    map_txt = tmp_path / "map.txt"
    assert map_txt.read_text(encoding="utf-8") == "slug1 slug1-abcdef123456.zip\n"
