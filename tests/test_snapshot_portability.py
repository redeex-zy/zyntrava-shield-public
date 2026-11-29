import json
import zipfile
from pathlib import Path

import pytest

import zyntrava.lab.snapshot as snapshots

ROOT = Path(__file__).resolve().parents[1]


def test_explicit_checkout_matches_imported_code_and_build_inputs(tmp_path):
    result = snapshots.snapshot(
        tmp_path, "complete", ROOT / "benchmarks/corpus-v1.json", source_root=ROOT
    )
    assert result["source_snapshot_packaging_complete"] is True
    assert result["source_snapshot_scope"] == "matched-checkout"
    with zipfile.ZipFile(tmp_path / result["source_snapshot"]) as archive:
        assert set(snapshots.METADATA) <= set(archive.namelist())
        assert "src/zyntrava/data/agent09-cases.json" in archive.namelist()
        assert not any("/out/" in n or n.endswith(".gguf") for n in archive.namelist())


def test_source_mismatch_is_rejected_without_creating_archive(tmp_path):
    with pytest.raises(ValueError, match="does not match"):
        snapshots.snapshot(
            tmp_path / "out", "wrong", ROOT / "benchmarks/corpus-v1.json", source_root=tmp_path
        )
    assert not (tmp_path / "out").exists()


def test_wheel_style_layout_does_not_harvest_cwd_or_require_repository(tmp_path, monkeypatch):
    source = tmp_path / "venv/lib/site-packages/zyntrava"
    (source / "lab").mkdir(parents=True)
    (source / "__init__.py").write_text("# synthetic package\n")
    (source / "lab/snapshot.py").write_text("# synthetic snapshot\n")
    monkeypatch.setattr(snapshots, "__file__", str(source / "lab/snapshot.py"))
    (tmp_path / "pyproject.toml").write_text("must not be included")
    (tmp_path / ".env").write_text("synthetic private marker")
    monkeypatch.chdir(tmp_path)
    corpus = ROOT / "benchmarks/corpus-v1.json"
    result = snapshots.snapshot(tmp_path / "out", "partial", corpus)
    assert result["source_snapshot_packaging_complete"] is False
    assert result["source_snapshot_scope"] == "installed-code-only"
    assert result["source_revision"] is None
    with zipfile.ZipFile(tmp_path / "out/partial-source.zip") as archive:
        assert set(archive.namelist()) == {
            "src/zyntrava/__init__.py",
            "src/zyntrava/lab/snapshot.py",
            "benchmarks/corpus-v1.json",
        }
        assert json.loads(archive.read("benchmarks/corpus-v1.json"))["version"]
