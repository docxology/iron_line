"""Regression tests for the repository-standard scripts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import check_distribution  # noqa: E402
import render_manuscript as render_script  # noqa: E402
from _docxology_standard import manuscript as shared_manuscript  # noqa: E402


def _run_versioning(root: Path, cwd: Path):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "check_versioning.py"), "--root", str(root)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def _metadata_tree(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / "src" / "iron_line").mkdir(parents=True)
    for name in ("pyproject.toml", "CITATION.cff", "CHANGELOG.md"):
        shutil.copy2(ROOT / name, root / name)
    shutil.copy2(
        ROOT / "src" / "iron_line" / "__init__.py", root / "src" / "iron_line" / "__init__.py"
    )
    return root


def _software_version(root):
    line = next(
        line
        for line in (root / "pyproject.toml").read_text(encoding="utf-8").splitlines()
        if line.startswith("version = ")
    )
    return line.split('"')[1]


def test_check_versioning_root_from_another_cwd(tmp_path):
    result = _run_versioning(ROOT, cwd=tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert f"version={_software_version(ROOT)}" in result.stdout
    assert "ok=True" in result.stdout
    assert "versioning.citation.title" in result.stdout
    assert "versioning.changelog.unreleased" in result.stdout


def test_check_versioning_rejects_bad_version(tmp_path):
    root = _metadata_tree(tmp_path)
    pyproject = root / "pyproject.toml"
    pyproject.write_text(
        pyproject.read_text(encoding="utf-8").replace(
            f'version = "{_software_version(root)}"', 'version = "0.2"'
        ),
        encoding="utf-8",
    )
    result = _run_versioning(root, cwd=tmp_path)
    assert result.returncode == 1
    assert "FAIL" in result.stdout


def test_check_versioning_requires_citation_fields(tmp_path):
    root = _metadata_tree(tmp_path)
    citation = root / "CITATION.cff"
    lines = [
        line
        for line in citation.read_text(encoding="utf-8").splitlines(keepends=True)
        if not line.startswith("title:") and not line.startswith("license:")
    ]
    citation.write_text("".join(lines), encoding="utf-8")
    result = _run_versioning(root, cwd=tmp_path)
    assert result.returncode == 1
    assert "FAIL" in result.stdout
    assert "versioning.citation.title" in result.stdout
    assert "versioning.citation.license" in result.stdout


def test_check_versioning_reports_missing_unreleased(tmp_path):
    root = _metadata_tree(tmp_path)
    changelog = root / "CHANGELOG.md"
    changelog.write_text(
        changelog.read_text(encoding="utf-8").replace("## [Unreleased]\n\n", ""),
        encoding="utf-8",
    )
    result = _run_versioning(root, cwd=tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "WARN" in result.stdout
    assert "versioning.changelog.unreleased" in result.stdout


def test_installed_under_prefix_resolves_symlinked_roots(tmp_path):
    real = tmp_path / "real"
    (real / "env" / "lib").mkdir(parents=True)
    link = tmp_path / "link"
    link.symlink_to(real, target_is_directory=True)
    origin = link / "env" / "lib" / "iron_line.py"
    origin.write_text("", encoding="utf-8")
    assert check_distribution._installed_under_prefix(origin, link)
    assert not check_distribution._installed_under_prefix(origin, tmp_path / "other")


def _manuscript_fixture(tmp_path: Path, module):
    root = tmp_path / "repo"
    shutil.copytree(ROOT / "docs" / "manuscript", root / "docs" / "manuscript")
    output = tmp_path / "output"
    module.render_manuscript(root, output_dir=output, formats=("md",))
    return root, output


def _statuses(module, root: Path, output: Path):
    return {item["check"]: item for item in module.check_manuscript(root, output)}


@pytest.mark.parametrize(
    "module",
    [render_script, shared_manuscript],
    ids=["render_script", "shared_manuscript"],
)
def test_manuscript_check_passes_current_sources(tmp_path, module):
    root, output = _manuscript_fixture(tmp_path, module)
    checks = _statuses(module, root, output)
    for check_id in (
        "manuscript.render.sources",
        "manuscript.render.source_set",
        "manuscript.render.config",
        "manuscript.render.bibliography",
        "manuscript.render.outputs",
    ):
        assert checks[check_id]["status"] == "pass"


@pytest.mark.parametrize(
    "module",
    [render_script, shared_manuscript],
    ids=["render_script", "shared_manuscript"],
)
@pytest.mark.parametrize("mutation", ["title", "version", "bibliography", "added", "removed"])
def test_manuscript_check_detects_source_and_metadata_mutations(tmp_path, module, mutation):
    root, output = _manuscript_fixture(tmp_path, module)
    base = root / "docs" / "manuscript"
    config_path = base / "config.yaml"
    if mutation in ("title", "version"):
        text = config_path.read_text(encoding="utf-8")
        if mutation == "title":
            text = text.replace("The Iron Line: ", "The Iron Line: Edited ", 1)
        else:
            text = text.replace(f'  version: "{_software_version(ROOT)}"', '  version: "0.2.3"', 1)
        config_path.write_text(text, encoding="utf-8")
        checks = _statuses(module, root, output)
        assert checks["manuscript.render.config"]["status"] == "fail"
        return
    if mutation == "bibliography":
        bib = base / "references.bib"
        bib.write_text(
            bib.read_text(encoding="utf-8") + "\n@misc{extra, title={Extra}}\n", encoding="utf-8"
        )
        checks = _statuses(module, root, output)
        assert checks["manuscript.render.bibliography"]["status"] == "fail"
        return
    text = config_path.read_text(encoding="utf-8")
    if mutation == "added":
        (base / "06-extra.md").write_text("# Extra\n\nAdded section.\n", encoding="utf-8")
        marker = '  - "99-references.md"\n'
        assert marker in text
        text = text.replace(marker, marker + '  - "06-extra.md"\n', 1)
    else:
        marker = '  - "99-references.md"\n'
        assert marker in text
        text = text.replace(marker, "", 1)
    config_path.write_text(text, encoding="utf-8")
    manifest_path = output / "render_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["config"] = hashlib.sha256(config_path.read_bytes()).hexdigest()
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    checks = _statuses(module, root, output)
    assert checks["manuscript.render.config"]["status"] == "pass"
    assert checks["manuscript.render.source_set"]["status"] == "fail"
    detail = checks["manuscript.render.source_set"]["detail"]
    if mutation == "added":
        assert "06-extra.md" in detail
    else:
        assert "99-references.md" in detail
