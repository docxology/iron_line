"""Native JSON and XML publication have distinct supported text domains."""

from xml.etree import ElementTree

import pytest

from iron_line import Declaration, canonical_json, read_recovery
from iron_line.figures import build_all
from test_recovery import scenario


@pytest.mark.parametrize("forbidden", ("\u0000", "\ufffe"))
def test_native_text_cannot_claim_unrenderable_svg(tmp_path, forbidden):
    selected = scenario(scenario_id="store-loss" + forbidden)
    declaration = Declaration(selected.subject_id, (selected,), ())
    report = read_recovery(declaration, as_of="2026-11-08")
    assert report["intake"][0]["status"] == "IRON_ACCEPTED"
    output = tmp_path / "figures"
    with pytest.raises(ValueError):
        build_all(output, declaration=declaration, as_of="2026-11-08")
    assert not (output / "figure_registry.json").exists()
    assert not any(output.glob("*.svg"))


def test_xml_metacharacters_and_supplementary_unicode_remain_renderable(tmp_path):
    selected = scenario(scenario_id="store&A<capacity>café𐀀")
    declaration = Declaration(selected.subject_id, (selected,), ())
    build_all(tmp_path, declaration=declaration, as_of="2026-11-08")
    document = ElementTree.fromstring((tmp_path / "iron-episode-comparisons.svg").read_bytes())
    assert selected.scenario_id in " ".join(document.itertext())


def test_real_rasterization_binds_every_episode_and_source(tmp_path):
    import hashlib
    import json
    import shutil
    from pathlib import Path
    from iron_line import content_digest
    from iron_line import figures
    from iron_line.figures import main
    from test_recovery import exercise

    if not shutil.which("rsvg-convert"):
        pytest.skip("real librsvg required")
    selected = scenario()
    declaration = Declaration(
        selected.subject_id,
        (selected,),
        (
            exercise(selected, exercise_id="miss", restore_seconds=2400),
            exercise(selected, exercise_id="later-good"),
        ),
    )
    source = tmp_path / "declaration.json"
    source.write_text(canonical_json(declaration.canonical()))
    output = tmp_path / "figures"
    assert main([str(source), "--as-of", "2026-10-20", "--output-dir", str(output), "--png"]) == 0
    registry = json.loads((output / "figure_registry.json").read_text())
    report = json.loads((output / "iron-figure-report.json").read_text())
    assert registry["report_ref"] == content_digest(report)
    assert registry["cover"] in registry["figures"]
    text = " ".join(
        ElementTree.fromstring((output / "iron-episode-comparisons.svg").read_bytes()).itertext()
    )
    assert "IRON_TARGET_MISSED" in text and "IRON_WITHIN_DECLARED_TARGETS" in text
    for entry in registry["figures"]:
        png = (output / entry["filename"]).read_bytes()
        assert png.startswith(b"\x89PNG\r\n\x1a\n")
        provenance = json.loads((output / entry["raster_provenance"]).read_text())
        assert provenance["png_sha256"] == hashlib.sha256(png).hexdigest()
        assert provenance["report_ref"] == content_digest(report)
        assert (
            provenance["builder_sha256"]
            == hashlib.sha256(Path(figures.__file__).read_bytes()).hexdigest()
        )


def test_rasterization_refuses_unregistered_or_altered_svg(tmp_path):
    from iron_line.figures import build_png

    selected = scenario()
    build_all(
        tmp_path, declaration=Declaration(selected.subject_id, (selected,), ()), as_of="2026-10-20"
    )
    with pytest.raises(ValueError, match="unknown or ambiguous"):
        build_png(tmp_path, "missing-figure")
    (tmp_path / "iron-line-cover.svg").write_text("<svg/>")
    with pytest.raises(ValueError, match="differs"):
        build_png(tmp_path, "iron-line-cover")


def test_rasterization_without_renderer_fails_honestly(tmp_path, monkeypatch):
    from iron_line import figures

    selected = scenario()
    build_all(
        tmp_path, declaration=Declaration(selected.subject_id, (selected,), ()), as_of="2026-10-20"
    )
    monkeypatch.delenv("IRON_LINE_RSVG_CONVERT", raising=False)
    monkeypatch.setattr(figures.shutil, "which", lambda name: None)
    with pytest.raises(RuntimeError, match="no PNG is fabricated"):
        figures.build_cover_png(tmp_path)
    assert not (tmp_path / "iron-line-cover.png").exists()
