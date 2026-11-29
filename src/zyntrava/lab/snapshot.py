"""Freeze actual imported source; packaging metadata requires a matching trusted checkout."""

import hashlib
import shutil
import subprocess  # nosec B404 -- fixed local Git metadata only.
import zipfile
from pathlib import Path
from typing import Any

METADATA = ("pyproject.toml", "uv.lock", "README.md", "LICENSE", "NOTICE", "scripts/hatch_build.py")


def _sources(directory: Path) -> dict[str, bytes]:
    return {p.relative_to(directory).as_posix(): p.read_bytes() for p in directory.rglob("*.py")}


def snapshot(
    output: Path, run_id: str, corpus_path: Path, *, source_root: Path | None = None
) -> dict[str, Any]:
    """Never discover a checkout from cwd or guess a wheel's surrounding directories.

    Installed wheels can freeze their imported code without repository metadata. An
    operator may explicitly select a trusted source checkout, whose Python bytes
    must match the imported implementation before it supplies packaging metadata.
    This is provenance checking, not permission to execute untrusted build hooks.
    """
    source = Path(__file__).resolve().parents[1]
    code = _sources(source)
    inferred = source.parents[1]
    root = (
        source_root.resolve()
        if source_root is not None
        else (inferred if (inferred / "pyproject.toml").is_file() else None)
    )
    if root is not None and _sources(root / "src/zyntrava") != code:
        raise ValueError("Snapshot checkout does not match the imported Python source")
    files = {"src/zyntrava/" + name: content for name, content in code.items()}
    for path in (source / "data").glob("*.json"):
        # Reviewed package data (including the SDK's case definitions), not runtime output.
        files["src/zyntrava/data/" + path.name] = path.read_bytes()
    if root is not None:
        for name in METADATA:
            if (root / name).is_file():
                files[name] = (root / name).read_bytes()
        # Curated source-only inputs. No compiled UI, model weights or runtime state.
        for directory, pattern in (
            ("benchmarks", "corpus-*.json"),
            ("models", "*.json"),
            ("scripts", "*.py"),
        ):
            for path in (root / directory).glob(pattern):
                if path.is_file():
                    files[path.relative_to(root).as_posix()] = path.read_bytes()
    else:
        for path in (source / "data").glob("*.json"):
            directory = "benchmarks" if path.name.startswith("corpus-") else "models"
            files[directory + "/" + path.name] = path.read_bytes()
    files["benchmarks/" + corpus_path.name] = corpus_path.read_bytes()
    digest = hashlib.sha256()
    for name, content in sorted(code.items()):
        digest.update(name.encode())
        digest.update(content)
    output.mkdir(parents=True, exist_ok=True)
    target = output / f"{run_id}-source.zip"
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as bundle:
        for name, content in sorted(files.items()):
            bundle.writestr(name, content)
    revision, dirty = None, None
    if root is not None and (root / ".git").exists() and (git := shutil.which("git")):
        revision = subprocess.check_output(  # noqa: S603 # nosec B603
            [git, "rev-parse", "HEAD"], cwd=root, text=True, timeout=10
        ).strip()
        dirty = bool(
            subprocess.check_output(  # noqa: S603 # nosec B603
                [git, "status", "--porcelain"], cwd=root, text=True, timeout=10
            ).strip()
        )
    complete = (
        all(name in files for name in METADATA)
        and all("benchmarks/corpus-v" + str(i) + ".json" in files for i in (1, 2, 3))
        and all(
            "models/" + name in files
            for name in ("local-model.json", "qwen3-0.6b.json", "qwen3-4b.json")
        )
    )
    return {
        "source_revision": revision,
        "source_worktree_dirty": dirty,
        "source_snapshot": target.name,
        "source_snapshot_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "source_snapshot_packaging_complete": complete,
        "source_snapshot_scope": "matched-checkout" if root is not None else "installed-code-only",
        "source_sha256": digest.hexdigest(),
    }
