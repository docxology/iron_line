"""Native JSON and XML publication have distinct supported text domains."""

import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import zlib
from xml.etree import ElementTree

import pytest

from iron_line import Declaration, canonical_json, content_digest, read_recovery
from iron_line.figures import build_all, build_png
from test_recovery import exercise, scenario


def _png_image(path: Path):
    """Decode an 8-bit RGB/RGBA non-interlaced PNG into rows of RGB bytes."""
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    offset = 8
    idat = bytearray()
    width = height = color_type = None
    while offset < len(data):
        length, kind = struct.unpack(">I4s", data[offset : offset + 8])
        chunk = data[offset + 8 : offset + 8 + length]
        offset += 12 + length
        if kind == b"IHDR":
            width, height, depth, color_type, compression, filter_method, interlace = struct.unpack(
                ">IIBBBBB", chunk
            )
            assert depth == 8 and compression == 0 and filter_method == 0
            assert interlace == 0 and color_type in (2, 6)
        elif kind == b"IDAT":
            idat.extend(chunk)
        elif kind == b"IEND":
            break
    assert width is not None and height is not None and color_type is not None
    channels = 3 if color_type == 2 else 4
    raw = zlib.decompress(bytes(idat))
    stride = width * channels
    rows = []
    previous = bytearray(stride)
    position = 0
    for _ in range(height):
        filter_type = raw[position]
        position += 1
        line = bytearray(raw[position : position + stride])
        position += stride
        if filter_type == 1:
            for index in range(channels, stride):
                line[index] = (line[index] + line[index - channels]) & 0xFF
        elif filter_type == 2:
            for index in range(stride):
                line[index] = (line[index] + previous[index]) & 0xFF
        elif filter_type == 3:
            for index in range(stride):
                left = line[index - channels] if index >= channels else 0
                line[index] = (line[index] + ((left + previous[index]) >> 1)) & 0xFF
        elif filter_type == 4:
            for index in range(stride):
                left = line[index - channels] if index >= channels else 0
                above = previous[index]
                upper_left = previous[index - channels] if index >= channels else 0
                estimate = left + above - upper_left
                left_distance = abs(estimate - left)
                above_distance = abs(estimate - above)
                corner_distance = abs(estimate - upper_left)
                predictor = (
                    left
                    if left_distance <= above_distance and left_distance <= corner_distance
                    else (above if above_distance <= corner_distance else upper_left)
                )
                line[index] = (line[index] + predictor) & 0xFF
        elif filter_type != 0:
            raise AssertionError(f"unsupported PNG filter {filter_type}")
        rows.append(bytes(line))
        previous = line
    return width, height, channels, rows


def _svg_card_boxes(path: Path):
    namespace = "{http://www.w3.org/2000/svg}"
    document = ElementTree.fromstring(path.read_bytes())
    boxes = []
    for rect in document.findall(namespace + "rect"):
        if all(key in rect.attrib for key in ("x", "y", "width", "height")):
            x = float(rect.attrib["x"])
            y = float(rect.attrib["y"])
            boxes.append((x, y, x + float(rect.attrib["width"]), y + float(rect.attrib["height"])))
    return boxes, float(document.attrib["width"]), float(document.attrib["height"])


@pytest.mark.parametrize("forbidden", ("\u0000", "\ufffe", "\x0b", "\x0c"))
@pytest.mark.parametrize("identity", ("scenario", "exercise"))
def test_native_text_cannot_claim_unrenderable_svg(tmp_path, forbidden, identity):
    selected = scenario(
        scenario_id="store-loss" + forbidden if identity == "scenario" else "store-loss"
    )
    recorded = exercise(
        selected, exercise_id="episode" + forbidden if identity == "exercise" else "episode"
    )
    declaration = Declaration(selected.subject_id, (selected,), (recorded,))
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


def test_long_ascii_and_cjk_ids_stay_within_cards_when_rasterized(tmp_path):
    if not shutil.which("rsvg-convert"):
        pytest.skip("real librsvg required")
    selected = scenario(scenario_id="W" * 58)
    declaration = Declaration(
        selected.subject_id,
        (selected,),
        (exercise(selected, exercise_id="資源" * 40),),
    )
    output = tmp_path / "figures"
    manifest = build_all(output, declaration=declaration, as_of="2026-10-20")
    background = (244, 247, 250)
    for entry in manifest["figures"]:
        figure_id = entry["figure_id"]
        png = build_png(output, figure_id)
        boxes, width, height = _svg_card_boxes(output / f"{figure_id}.svg")
        png_width, png_height, channels, rows = _png_image(png)
        assert png_width == int(width) and png_height == int(height)
        allowed = [
            (
                int(x0) - 2,
                int(y0) - 2,
                int(x1) + 2,
                int(y1) + 2,
            )
            for x0, y0, x1, y1 in boxes
        ]
        for y in range(103, png_height):
            row = rows[y]
            for x in range(png_width):
                if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in allowed):
                    continue
                index = x * channels
                pixel = (row[index], row[index + 1], row[index + 2])
                assert pixel == background, (
                    f"{figure_id} painted ({x}, {y}) outside its cards: {pixel}"
                )


def test_real_rasterization_binds_every_episode_and_source(tmp_path):
    from iron_line.figures import main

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
    cover = ElementTree.fromstring((output / "iron-line-cover.svg").read_bytes())
    cover_text = " ".join(cover.itertext())
    assert "Worked pipeline" in cover_text
    assert "1  IRON_TARGET_MISSED" in cover_text
    assert "1  IRON_WITHIN_DECLARED_TARGETS" in cover_text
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
        assert provenance["registry_digest"] == report["registry_digest"]
        svg = (output / f"{entry['figure_id']}.svg").read_bytes()
        assert provenance["svg_sha256"] == hashlib.sha256(svg).hexdigest()
    # A fully rasterized registry remains valid for another real render.
    assert build_png(output, "iron-line-cover").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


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


@pytest.mark.parametrize(
    "identifiers",
    [
        ("store loss", "store\nloss"),
        ("run A", "run\tA"),
        ("run A", "run  A"),
        ("run A", " run A "),
        ("run\\tA", "run\tA"),
        ("run A", "run\u00a0A"),
        ("run A", "run\rA"),
    ],
)
def test_displayed_identities_round_trip_without_whitespace_collisions(tmp_path, identifiers):
    scenarios = tuple(scenario(scenario_id=value) for value in identifiers)
    declaration = Declaration(
        scenarios[0].subject_id,
        scenarios,
        tuple(exercise(s, exercise_id=value) for s, value in zip(scenarios, identifiers)),
    )
    manifest = build_all(tmp_path, declaration=declaration, as_of="2026-10-20")
    entry = next(e for e in manifest["figures"] if e["figure_id"] == "iron-episode-comparisons")
    document = ElementTree.fromstring((tmp_path / entry["filename"]).read_bytes())
    visible = " ".join(
        element.text or "" for element in document.iter("{http://www.w3.org/2000/svg}text")
    )
    for text in (visible, entry["alt_text"]):
        for label in ("Scenario", "Episode"):
            spellings = re.findall(label + r' ("(?:[^"\\]|\\.)*"):', text)
            assert len(set(spellings)) == len(identifiers)
            assert tuple(json.loads(value) for value in spellings) == identifiers
    retained = json.loads((tmp_path / "iron-figure-report.json").read_text())
    assert retained == read_recovery(declaration, as_of="2026-10-20")
    assert manifest["report_ref"] == content_digest(retained)


@pytest.mark.parametrize(
    "change",
    [
        "manifest-report",
        "manifest-registry",
        "entry-report",
        "cover-report",
        "retained-report",
        "coherent-swapped-metadata",
        "resigned-svg",
        "resigned-favorable-report",
        "caption",
        "missing-entry",
        "duplicate-entry",
    ],
)
def test_rasterization_rejects_mixed_context_before_renderer(tmp_path, monkeypatch, change):
    selected = scenario()
    declaration = Declaration(
        selected.subject_id, (selected,), (exercise(selected, restore_seconds=2400),)
    )
    output = tmp_path / "original"
    manifest = build_all(output, declaration=declaration, as_of="2026-10-20")
    other = tmp_path / "other"
    replacement = build_all(other, declaration=declaration, as_of="2026-10-21")
    figure_id = "iron-episode-comparisons"
    entry = next(e for e in manifest["figures"] if e["figure_id"] == figure_id)
    if change == "manifest-report":
        manifest["report_ref"] = replacement["report_ref"]
    elif change == "manifest-registry":
        manifest["registry_digest"] = content_digest({"different": "registry"})
    elif change == "entry-report":
        entry["report_ref"] = replacement["report_ref"]
    elif change == "cover-report":
        manifest["cover"]["report_ref"] = replacement["report_ref"]
    elif change == "retained-report":
        (output / "iron-figure-report.json").write_bytes(
            (other / "iron-figure-report.json").read_bytes()
        )
    elif change == "coherent-swapped-metadata":
        manifest = replacement
        (output / "iron-figure-report.json").write_bytes(
            (other / "iron-figure-report.json").read_bytes()
        )
    elif change == "resigned-svg":
        source = b'<svg xmlns="http://www.w3.org/2000/svg"/>'
        (output / f"{figure_id}.svg").write_bytes(source)
        entry["svg_sha256"] = hashlib.sha256(source).hexdigest()
        entry["bytes"] = len(source)
    elif change == "resigned-favorable-report":
        report_path = output / "iron-figure-report.json"
        report = json.loads(report_path.read_text())
        report["scenarios"][0]["episodes"][0]["status"] = "IRON_WITHIN_DECLARED_TARGETS"
        report_path.write_text(canonical_json(report))
        manifest["report_ref"] = content_digest(report)
        for item in manifest["figures"]:
            item["report_ref"] = manifest["report_ref"]
        manifest["cover"]["report_ref"] = manifest["report_ref"]
    elif change == "caption":
        entry["caption"] = "Unrelated record."
    elif change == "missing-entry":
        manifest["figures"].pop(0)
    else:
        manifest["figures"].append(dict(entry))
    (output / "figure_registry.json").write_text(canonical_json(manifest))
    # A nonexistent real executable path is a discriminating ordering control:
    # correspondence rejection must precede resolution, not mock a renderer.
    monkeypatch.setenv("IRON_LINE_RSVG_CONVERT", str(tmp_path / "absent-rsvg-convert"))
    with pytest.raises(ValueError):
        build_png(output, figure_id)
    assert not list(output.glob("*.png"))
    assert not list(output.glob("*.provenance.json"))


def test_svg_only_rebuild_invalidates_owned_rasters_and_keeps_caller_files(tmp_path):
    selected = scenario()
    output = tmp_path / "figures"
    first = Declaration(selected.subject_id, (selected,), (exercise(selected),))
    prior = build_all(output, declaration=first, as_of="2026-10-20")
    caller_files = {
        "caller.png": b"caller image",
        "caller.provenance.json": b'{"caller":true}',
        "notes.txt": b"caller note",
    }
    for name, contents in caller_files.items():
        (output / name).write_bytes(contents)
    for entry in prior["figures"]:
        figure_id = entry["figure_id"]
        (output / f"{figure_id}.png").write_bytes(b"\x89PNG\r\n\x1a\nstale")
        (output / f"{figure_id}.provenance.json").write_text("{}", encoding="utf-8")
    replacement = build_all(
        output,
        declaration=Declaration(
            selected.subject_id, (selected,), (exercise(selected, restore_seconds=2400),)
        ),
        as_of="2026-10-20",
    )
    for entry in replacement["figures"]:
        assert entry["format"] == "deterministic SVG"
        figure_id = entry["figure_id"]
        assert not (output / f"{figure_id}.png").exists()
        assert not (output / f"{figure_id}.provenance.json").exists()
    for name, contents in caller_files.items():
        assert (output / name).read_bytes() == contents
    assert json.loads((output / "figure_registry.json").read_text()) == replacement


def test_failed_rebuild_invalidates_owned_rasters_and_registry(tmp_path, monkeypatch):
    selected = scenario()
    output = tmp_path / "figures"
    declaration = Declaration(selected.subject_id, (selected,), (exercise(selected),))
    prior = build_all(output, declaration=declaration, as_of="2026-10-20")
    for entry in prior["figures"]:
        figure_id = entry["figure_id"]
        (output / f"{figure_id}.png").write_bytes(b"\x89PNG\r\n\x1a\nstale")
        (output / f"{figure_id}.provenance.json").write_text("{}", encoding="utf-8")
    original_write_text = Path.write_text

    def fail_registry(self, *args, **kwargs):
        if self.name == "figure_registry.json":
            raise OSError("simulated registry write failure")
        return original_write_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail_registry)
    with pytest.raises(OSError, match="simulated registry write failure"):
        build_all(output, declaration=declaration, as_of="2026-10-20")
    assert not (output / "figure_registry.json").exists()
    for entry in prior["figures"]:
        figure_id = entry["figure_id"]
        assert not (output / f"{figure_id}.png").exists()
        assert not (output / f"{figure_id}.provenance.json").exists()


def test_rasterization_without_renderer_fails_honestly(tmp_path, monkeypatch):
    selected = scenario()
    build_all(
        tmp_path,
        declaration=Declaration(selected.subject_id, (selected,), (exercise(selected),)),
        as_of="2026-10-20",
    )
    monkeypatch.setenv("PATH", "")
    monkeypatch.delenv("IRON_LINE_RSVG_CONVERT", raising=False)
    with pytest.raises(RuntimeError, match="no PNG is fabricated"):
        build_png(tmp_path, "iron-line-cover")
    assert not (tmp_path / "iron-line-cover.png").exists()


def test_large_metric_tokens_remain_complete_in_svg_and_accessible_text(tmp_path):
    target = 10**5000
    selected = scenario(max_restore_seconds=target)
    declaration = Declaration(
        selected.subject_id,
        (selected,),
        (exercise(selected, restore_seconds=target + 1),),
    )
    manifest = build_all(tmp_path, declaration=declaration, as_of="2026-10-20")
    entry = next(
        row for row in manifest["figures"] if row["figure_id"] == "iron-episode-comparisons"
    )
    token = "1" + "0" * 4999 + "1"
    document = ElementTree.fromstring((tmp_path / entry["filename"]).read_bytes())
    visible = "".join(
        element.text or "" for element in document.iter("{http://www.w3.org/2000/svg}text")
    )
    assert "measured " + token + " s" in visible
    assert "measured " + token + " s" in entry["alt_text"]
    assert "difference +1 s" in visible
    height = float(document.get("height"))
    for element in document.iter("{http://www.w3.org/2000/svg}text"):
        assert float(element.get("y")) + float(element.get("font-size")) <= height
