"""Deterministic native SVGs; real librsvg PNGs and honest provenance."""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Iterable
from datetime import date
import hashlib
from html import escape
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import unicodedata
from typing import Any

from . import (
    __version__,
    canonical_json,
    content_digest,
    read_recovery,
    report_envelope,
    registry_digest,
    strict_loads,
)

FIGURE_REGISTRY_JSON = "figure_registry.json"
COVER_ID = "iron-line-cover"
_CARD_TEXT_WIDTH = 1040


def _xml_text(value):
    """Reject raw XML-forbidden text before any display transformation."""
    for character in value:
        point = ord(character)
        if (
            point in (0x9, 0xA, 0xD)
            or 0x20 <= point <= 0xD7FF
            or 0xE000 <= point <= 0xFFFD
            or 0x10000 <= point <= 0x10FFFF
        ):
            continue
        raise ValueError("SVG export requires XML 1.0-compatible text")


def _display_id(value):
    if value is None:
        return "None"
    _xml_text(value)
    # JSON quotes/backslash escapes distinguish literal escape sequences.
    # Escape every remaining whitespace scalar, including ordinary spaces.
    return "".join(
        f"\\u{ord(character):04x}" if character.isspace() else character
        for character in json.dumps(value, ensure_ascii=False)
    )


def _svg(title, description, sections):
    for value in (title, description):
        _xml_text(value)
    width = 1200
    body = [
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
        '<rect width="100%" height="100%" fill="#f4f7fa"/>',
        '<rect width="1200" height="102" fill="#17263b"/>',
        f'<text x="44" y="64" font-size="40" font-weight="bold" fill="white">{escape(title)}</text>',
    ]
    y = 132
    for label, lines, accent in sections:
        wrapped_label = _lines(label, _CARD_TEXT_WIDTH, 25)
        wrapped_lines = [part for line in lines for part in _lines(line, _CARD_TEXT_WIDTH, 24)]
        block_height = 38 + 35 * len(wrapped_label) + 31 * len(wrapped_lines)
        body.append(
            f'<rect x="42" y="{y}" width="1116" height="{block_height}" fill="white" stroke="#acb9c8"/>'
        )
        body.append(f'<rect x="42" y="{y}" width="8" height="{block_height}" fill="{accent}"/>')
        text_y = y + 35
        for part in wrapped_label:
            body.append(
                f'<text x="70" y="{text_y}" font-size="25" font-weight="bold" fill="{accent}">{escape(part)}</text>'
            )
            text_y += 35
        for part in wrapped_lines:
            body.append(
                f'<text x="70" y="{text_y}" font-size="24" fill="#17263b">{escape(part)}</text>'
            )
            text_y += 31
        y += block_height + 15
    height = y + 15
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc" font-family="DejaVu Sans, sans-serif">',
            *body,
            "</svg>",
            "",
        ]
    )


def _glyph_em(character: str) -> float:
    """Conservative advance width in em for DejaVu Sans and CJK fallbacks."""
    if unicodedata.combining(character):
        return 0.0
    east_asian = unicodedata.east_asian_width(character)
    if east_asian in ("W", "F"):
        return 1.15
    if east_asian == "A":
        return 1.05
    if ord(character) > 0x7F:
        return 1.0
    if character == " ":
        return 0.4
    if character in "ilI.,:;'`!|":
        return 0.45
    if character in "MWmw@%&—–…":
        return 1.05
    if character.isupper():
        return 0.85
    if character in "0123456789":
        return 0.72
    return 0.75


def _lines(text, max_width=_CARD_TEXT_WIDTH, font_size=24):
    """Wrap *text* by conservative glyph width, preserving all characters."""
    _xml_text(text)
    lines = []
    remaining = text
    while remaining:
        width = 0.0
        index = 0
        last_space = -1
        while index < len(remaining):
            character = remaining[index]
            advance = _glyph_em(character) * font_size
            if index > 0 and width + advance > max_width:
                break
            if character == " ":
                last_space = index
            width += advance
            index += 1
        if index == len(remaining):
            lines.append(remaining)
            break
        if index == 0:
            index = 1
        cut = last_space + 1 if last_space > 0 else index
        lines.append(remaining[:cut])
        remaining = remaining[cut:]
    return lines or [""]


def _metric_text(value):
    return "None" if value is None else canonical_json(value)


def _figure_projection(report):
    """Pure deterministic plate/registry projection of a complete native report."""
    neutral = "#263e59"
    caution = "#903e29"
    evidence = "#205653"
    read_context = f"Review date {report['review_date']} | {report['read_state']}"
    episode_sections = [("Declared review", [read_context], neutral)]
    statuses = Counter()
    for scenario in report["scenarios"]:
        episode_sections.append(
            (f"Scenario {_display_id(scenario['scenario_id'])}:", [scenario["status"]], neutral)
        )
        for episode in scenario["episodes"]:
            status = episode["status"]
            statuses[status] += 1
            lines = [f"{status} | age (days) {episode['age_days']}"]
            for metric, label in (
                ("restore", "Restoration"),
                ("recovery_point_gap", "Recovery point gap"),
            ):
                comparison = episode["comparisons"][metric]
                delta = comparison["over_limit_seconds"]
                sign = "+" if delta is not None and delta > 0 else ""
                lines.append(
                    f"{label}: measured {_metric_text(comparison['measured_seconds'])} s; "
                    f"limit {_metric_text(comparison['limit_seconds'])} s; "
                    f"difference {sign}{_metric_text(delta)} s"
                )
            lines.append("Flags: " + (", ".join(episode["flags"]) or "none"))
            episode_sections.append(
                (
                    f"Episode {_display_id(episode['exercise_id'])}:",
                    lines,
                    evidence if status == "IRON_WITHIN_DECLARED_TARGETS" else caution,
                )
            )
    intake = f"Retained intake rows: {len(report['intake'])}; unassigned exercises: {len(report['unassigned_exercises'])}."
    episode_sections.append(
        ("Intake and interpretation", [intake, "Each episode is read separately."], neutral)
    )
    cover_sections = [
        (
            "Worked pipeline",
            [
                "Daniel Ari Friedman | Active Inference Institute",
                f"Version {__version__} | {read_context}",
            ],
            neutral,
        ),
        (
            "1. Declare the comparison",
            [
                "Disruption, acceptable restored condition, procedure and environment.",
                "Set required outcomes, time limits and a calendar review window.",
            ],
            neutral,
        ),
        (
            "2. Evaluate each recorded episode",
            [
                "Match the scenario and check the date. Compare seconds and outcomes.",
                "Retain missed targets, missing material and aging flags together.",
            ],
            caution,
        ),
        (
            "3. Read the episode vector",
            [
                *(f"{count}  {status}" for status, count in statuses.items()),
                intake,
                "The full report and its replay preserve each comparison.",
            ],
            evidence,
        ),
    ]
    captions = {
        COVER_ID: (
            "The Iron Line",
            "Worked pipeline from a declared disruption to separate episode comparisons. Counts describe the supplied records.",
            cover_sections,
        ),
        "iron-episode-comparisons": (
            "Recorded recovery episodes",
            "Compare each measured value with its limit in seconds. Difference means measured minus limit. Each supplied episode has its own findings.",
            episode_sections,
        ),
    }
    sources = {
        figure_id: _svg(title, caption, sections)
        for figure_id, (title, caption, sections) in captions.items()
    }
    entries = []
    for figure_id, (title, caption, sections) in captions.items():
        accessible_text = " ".join(text for label, lines, _ in sections for text in (label, *lines))
        source = sources[figure_id]
        filename = f"{figure_id}.svg"
        entries.append(
            {
                "figure_id": figure_id,
                "label": "fig:" + figure_id,
                "title": title,
                "filename": filename,
                "caption": caption,
                "alt_text": caption + " " + accessible_text,
                "bytes": len(source.encode("utf-8")),
                "format": "deterministic SVG",
                "source": "Complete native Iron report",
                "generated_by": "iron_line.figures.build_all",
                "svg_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
                "report_ref": content_digest(report),
            }
        )
    manifest = {
        "schema_version": "2.0",
        "package_version": __version__,
        "registry_digest": registry_digest(),
        "report_ref": content_digest(report),
        "review_date": report["review_date"],
        "figures": entries,
        "cover": dict(next(e for e in entries if e["figure_id"] == COVER_ID)),
    }
    return manifest, sources


def _invalidate_rasters(output_dir: Path, figure_ids: Iterable[str]) -> None:
    (output_dir / FIGURE_REGISTRY_JSON).unlink(missing_ok=True)
    for figure_id in figure_ids:
        for suffix in (".png", ".provenance.json"):
            (output_dir / (figure_id + suffix)).unlink(missing_ok=True)


def build_all(output_dir: str | Path, *, declaration: Any, as_of: date | str) -> dict[str, Any]:
    """Build plates from the complete evaluated report, not independently computed examples."""
    report = read_recovery(declaration, as_of=as_of)
    manifest, sources = _figure_projection(report)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    _invalidate_rasters(output_dir, sources)
    try:
        for figure_id, source in sources.items():
            (output_dir / f"{figure_id}.svg").write_text(source, encoding="utf-8")
        (output_dir / "iron-figure-report.json").write_text(
            canonical_json(report) + "\n", encoding="utf-8"
        )
        (output_dir / FIGURE_REGISTRY_JSON).write_text(
            canonical_json(manifest) + "\n", encoding="utf-8"
        )
    except BaseException:
        _invalidate_rasters(output_dir, sources)
        raise
    return manifest


def _validate_figure_set(output_dir, manifest):
    report = strict_loads((output_dir / "iron-figure-report.json").read_text(encoding="utf-8"))
    # Reproduce the complete report, including raw intake and all nonclaims.
    # This is the same native correspondence boundary as envelope export.
    report_envelope(report)
    expected, sources = _figure_projection(report)
    if (
        type(manifest) is not dict
        or type(manifest.get("figures")) is not list
        or len(manifest["figures"]) != len(expected["figures"])
    ):
        raise ValueError("figure registry differs from native report projection")
    for entry, projected in zip(manifest["figures"], expected["figures"]):
        if type(entry) is not dict:
            raise ValueError("figure registry differs from native report projection")
        figure_id = projected["figure_id"]
        if (output_dir / f"{figure_id}.svg").read_bytes() != sources[figure_id].encode("utf-8"):
            raise ValueError("SVG differs from native report projection")
        # Rasterization changes only these registered output fields. Preserve
        # support for mixed SVG/PNG sets and repeated real rasterization.
        if entry.get("format") == "PNG with renderer provenance":
            png = output_dir / f"{figure_id}.png"
            png_bytes = png.read_bytes()
            if not png_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError("registered raster is not a PNG")
            projected.update(
                {
                    "filename": png.name,
                    "format": "PNG with renderer provenance",
                    "bytes": len(png_bytes),
                    "raster_provenance": f"{figure_id}.provenance.json",
                }
            )
    expected["cover"] = dict(next(e for e in expected["figures"] if e["figure_id"] == COVER_ID))
    if canonical_json(manifest) != canonical_json(expected):
        raise ValueError("figure registry differs from native report projection")


def build_png(output_dir: str | Path, figure_id: str) -> Path:
    output_dir = Path(output_dir)
    manifest_path = output_dir / FIGURE_REGISTRY_JSON
    manifest = strict_loads(manifest_path.read_text(encoding="utf-8"))
    if type(manifest) is not dict or type(manifest.get("figures")) is not list:
        raise ValueError("invalid figure registry")
    entries = [
        e for e in manifest["figures"] if type(e) is dict and e.get("figure_id") == figure_id
    ]
    if len(entries) != 1:
        raise ValueError("unknown or ambiguous figure id")
    _validate_figure_set(output_dir, manifest)
    entry = entries[0]
    svg = output_dir / f"{figure_id}.svg"
    png = output_dir / f"{figure_id}.png"
    renderer = os.environ.get("IRON_LINE_RSVG_CONVERT") or shutil.which("rsvg-convert")
    if not renderer:
        raise RuntimeError(
            "Install librsvg (rsvg-convert), or set IRON_LINE_RSVG_CONVERT; no PNG is fabricated."
        )
    executable = Path(shutil.which(renderer) or renderer).resolve(strict=True)
    version = subprocess.run(
        [str(executable), "--version"], check=True, capture_output=True, text=True
    ).stdout.strip()
    subprocess.run([str(executable), str(svg), "--output", str(png)], check=True)
    png_bytes = png.read_bytes()
    if not png_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError("renderer did not produce a PNG")
    font_tool = shutil.which("fc-list")
    fonts = (
        subprocess.run([font_tool], check=True, capture_output=True).stdout if font_tool else None
    )
    provenance = {
        "schema_version": "iron.raster-provenance/1.0",
        "renderer_path": str(executable),
        "renderer_version": version,
        "renderer_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "environment": {
            key: os.environ.get(key)
            for key in ("LANG", "LC_ALL", "FONTCONFIG_FILE", "FONTCONFIG_PATH")
        },
        "font_inventory_sha256": hashlib.sha256(fonts).hexdigest() if fonts is not None else None,
        "builder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "native_core_sha256": hashlib.sha256(
            Path(__file__).with_name("core.py").read_bytes()
        ).hexdigest(),
        "svg_sha256": entry["svg_sha256"],
        "png_sha256": hashlib.sha256(png_bytes).hexdigest(),
        "report_ref": manifest["report_ref"],
        "registry_digest": manifest["registry_digest"],
        "reproduction_boundary": "Byte identity requires the same renderer, libraries, fonts and environment; inventory hashes do not package those dependencies.",
    }
    receipt_path = output_dir / f"{figure_id}.provenance.json"
    receipt_path.write_text(canonical_json(provenance) + "\n", encoding="utf-8")
    entry.update(
        {
            "filename": png.name,
            "format": "PNG with renderer provenance",
            "bytes": len(png_bytes),
            "raster_provenance": receipt_path.name,
        }
    )
    if figure_id == COVER_ID:
        manifest["cover"] = dict(entry)
    manifest_path.write_text(canonical_json(manifest) + "\n", encoding="utf-8")
    return png


def build_cover_png(output_dir: str | Path) -> Path:
    return build_png(output_dir, COVER_ID)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build all native Iron plates; no measurement or provenance invented."
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("output/figures"))
    parser.add_argument(
        "--png", action="store_true", help="Require real librsvg rasterization of every plate"
    )
    args = parser.parse_args(argv)
    manifest = build_all(
        args.output_dir,
        declaration=strict_loads(args.input.read_text(encoding="utf-8")),
        as_of=args.as_of,
    )
    if args.png:
        for entry in manifest["figures"]:
            build_png(args.output_dir, entry["figure_id"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
