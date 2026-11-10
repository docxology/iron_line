"""Deterministic native SVGs; real librsvg PNGs and honest provenance."""

from __future__ import annotations

import argparse
import hashlib
from html import escape
from itertools import chain
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import textwrap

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


def _svg(title, description, lines, *, cover=False):
    for value in chain((title, description), lines):
        _xml_text(value)
    lines = [part for line in lines for part in _lines(line)]
    height = max(420, 150 + 29 * len(lines))
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
        f'<rect width="1200" height="{height}" fill="#f8fafc"/>',
        f'<rect x="16" y="16" width="1168" height="{height - 32}" fill="none" stroke="#263747" stroke-width="4"/>',
        '<path d="M40 98H1160" stroke="#263747" stroke-width="3"/>',
        f'<text x="40" y="66" font-family="sans-serif" font-size="30" fill="#152434">{escape(title)}</text>',
    ]
    if cover:
        body.append(
            '<path d="M1060 150V280M1025 170L1095 240M1095 170L1025 240" fill="none" stroke="#43596d" stroke-width="6"/>'
        )
    for index, line in enumerate(lines):
        body.append(
            f'<text x="40" y="{135 + index * 29}" font-family="sans-serif" font-size="20" fill="#152434">{escape(line)}</text>'
        )
    body.append("</svg>")
    return "\n".join(body) + "\n"


def _lines(text):
    _xml_text(text)
    return textwrap.wrap(
        text,
        width=96,
        break_long_words=True,
        break_on_hyphens=False,
        replace_whitespace=False,
        drop_whitespace=False,
    ) or [""]


def _metric_text(value):
    return "None" if value is None else canonical_json(value)


def _figure_projection(report):
    """Pure deterministic plate/registry projection of a complete native report."""
    lines = [
        f"Review date: {report['review_date']} | Read state: {report['read_state']}",
        "Every recorded episode remains separate; no scenario success aggregate.",
    ]
    for scenario in report["scenarios"]:
        lines.append(f"Scenario {_display_id(scenario['scenario_id'])}: {scenario['status']}")
        for episode in scenario["episodes"]:
            lines.append(
                f"Episode {_display_id(episode['exercise_id'])}: {episode['status']} | age {episode['age_days']} days"
            )
            for metric in ("restore", "recovery_point_gap"):
                comparison = episode["comparisons"][metric]
                lines.append(
                    f"  {metric}: measured {_metric_text(comparison['measured_seconds'])} s; "
                    f"limit {_metric_text(comparison['limit_seconds'])} s; "
                    f"over-limit delta {_metric_text(comparison['over_limit_seconds'])} s"
                )
            lines.append("  flags: " + (", ".join(episode["flags"]) or "none"))
    lines.append(
        f"Retained intake rows: {len(report['intake'])}; unassigned exercises: {len(report['unassigned_exercises'])}."
    )
    captions = {
        COVER_ID: (
            "The Iron Line",
            "Symbolic cover: bounded recovery documentation, not a measured recovery result.",
            [
                "Documented recovery and recorded target comparisons",
                f"Version {__version__} | November 9, 2026",
                "Daniel Ari Friedman | Active Inference Institute",
                "SYMBOLIC COVER — NOT A MEASURED OUTCOME",
                "A disruption is bounded. Every contrary episode stays visible.",
                "No recovery, resilience, uptime, consent, or permission certification.",
            ],
            True,
        ),
        "iron-episode-comparisons": (
            "Recorded recovery episodes",
            "All scenario and episode statuses and metric comparisons from the caller-supplied native report; observations and declaration provenance are not authenticated.",
            lines,
            False,
        ),
    }
    sources = {
        figure_id: _svg(title, caption, plate_lines, cover=cover)
        for figure_id, (title, caption, plate_lines, cover) in captions.items()
    }
    entries = []
    for figure_id, (title, caption, plate_lines, cover) in captions.items():
        source = sources[figure_id]
        filename = f"{figure_id}.svg"
        entries.append(
            {
                "figure_id": figure_id,
                "label": "fig:" + figure_id,
                "title": title,
                "filename": filename,
                "caption": caption,
                "alt_text": caption + " " + " ".join(plate_lines),
                "bytes": len(source.encode("utf-8")),
                "format": "deterministic SVG",
                "source": "Complete native Iron report; cover is symbolic",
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


def build_all(output_dir, *, declaration, as_of):
    """Build plates from the complete evaluated report, not independently computed examples."""
    report = read_recovery(declaration, as_of=as_of)
    manifest, sources = _figure_projection(report)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for figure_id, source in sources.items():
        (output_dir / f"{figure_id}.svg").write_text(source, encoding="utf-8")
    (output_dir / "iron-figure-report.json").write_text(
        canonical_json(report) + "\n", encoding="utf-8"
    )
    (output_dir / FIGURE_REGISTRY_JSON).write_text(
        canonical_json(manifest) + "\n", encoding="utf-8"
    )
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


def build_png(output_dir, figure_id):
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


def build_cover_png(output_dir):
    return build_png(output_dir, COVER_ID)


def main(argv=None):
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
