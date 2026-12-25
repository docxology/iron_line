"""Exercise public type information in an installed Iron distribution."""

from pathlib import Path
from typing import Any

from iron_line import (
    Declaration,
    archive_recovery,
    canonical_json,
    content_digest,
    read_recovery,
    replay_archive,
    report_envelope,
    strict_loads,
)
from iron_line.figures import build_all, build_cover_png, build_png


def check_declaration(declaration: Declaration) -> dict[str, Any]:
    report = read_recovery(declaration, as_of="2026-10-20")
    archive = archive_recovery(declaration, as_of="2026-10-20")
    replayed = replay_archive(archive)
    assert canonical_json(replayed) == canonical_json(report)
    envelope = report_envelope(report, source_snapshot_refs=())
    assert envelope["report_ref"] == content_digest(report).removeprefix("sha256:")
    return report


def check_figures(path: Path, output_dir: Path) -> dict[str, Any]:
    declaration = strict_loads(path.read_text(encoding="utf-8"))
    manifest = build_all(output_dir, declaration=declaration, as_of="2026-10-20")
    png: Path = build_png(output_dir, "iron-line-cover")
    cover: Path = build_cover_png(output_dir)
    assert png.name == cover.name
    return manifest
