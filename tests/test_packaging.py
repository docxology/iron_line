"""Packaging, typing and clean-checkout manuscript source checks."""

from pathlib import Path
import re

import iron_line
from iron_line import strict_loads
from iron_line.figures import build_all

ROOT = Path(__file__).resolve().parents[1]


def test_installed_package_ships_py_typed_marker():
    assert (Path(iron_line.__file__).parent / "py.typed").is_file()


def test_build_backend_is_pinned_in_pyproject_and_lock():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^requires = \["setuptools==([0-9][^"]*)"\]$', pyproject, re.MULTILINE)
    assert match, "build-system requires must pin an exact setuptools release"
    version = match.group(1)
    assert f'"setuptools=={version}"' in pyproject.split("[project]", 1)[1]
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8")
    assert re.search(
        rf'^name = "setuptools"\nversion = "{re.escape(version)}"$', lock, re.MULTILINE
    )


def test_tracked_manuscript_figures_match_native_builder(tmp_path):
    declaration = strict_loads(
        (ROOT / "data" / "examples" / "recovery.json").read_text(encoding="utf-8")
    )
    manifest = build_all(tmp_path, declaration=declaration, as_of="2026-10-20")
    for entry in manifest["figures"]:
        figure_id = entry["figure_id"]
        tracked = ROOT / "docs" / "manuscript" / "figures" / f"{figure_id}.svg"
        assert tracked.read_bytes() == (tmp_path / f"{figure_id}.svg").read_bytes()


def test_manuscript_sources_reference_clean_checkout_svg_plates():
    manuscript = ROOT / "docs" / "manuscript"
    config = (manuscript / "config.yaml").read_text(encoding="utf-8")
    match = re.search(r'^\s+image:\s+"([^"]+)"$', config, re.MULTILINE)
    assert match
    cover = match.group(1)
    assert not cover.startswith("../../")
    assert (manuscript / cover).is_file()
    examples = (manuscript / "03-examples.md").read_text(encoding="utf-8")
    targets = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", examples)
    assert targets
    for target in targets:
        assert not target.startswith("../../")
        assert (manuscript / target).is_file()
