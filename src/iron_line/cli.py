"""Thin strict-JSON CLI; findings are data, not exit-code certification."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from . import (
    DeclarationError,
    __version__,
    archive_recovery,
    canonical_json,
    read_recovery,
    replay_archive,
    report_envelope,
    strict_loads,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="iron-line",
        description="Compare every recorded recovery episode with its declared scenario and targets.",
        epilog="Exit 0 means a result was written. Exit 2 means the command or input was rejected.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    descriptions = {
        "report": "Compare recorded episodes from a declaration.",
        "archive": "Save the declaration, policy and complete report together.",
        "envelope": "Export the report's canonical Line envelope.",
        "replay": "Reproduce the full report from an archive.",
    }
    for name, description in descriptions.items():
        command = commands.add_parser(name, help=description, description=description)
        command.add_argument("input", type=Path, help="path to the strict JSON input")
        command.add_argument("--output", type=Path, help="write canonical JSON to a file")
        if name != "replay":
            command.add_argument(
                "--as-of", required=True, help="Exact YYYY-MM-DD; no implicit today"
            )
        if name == "envelope":
            command.add_argument(
                "--source-snapshot-ref",
                action="append",
                default=[],
                help="declare a source reference (repeatable)",
            )
    args = parser.parse_args(argv)
    try:
        value = strict_loads(args.input.read_text(encoding="utf-8"))
        if args.command == "replay":
            result = replay_archive(value)
        elif args.command == "archive":
            result = archive_recovery(value, as_of=args.as_of)
        else:
            result = read_recovery(value, as_of=args.as_of)
            if args.command == "envelope":
                result = report_envelope(result, source_snapshot_refs=args.source_snapshot_ref)
        text = canonical_json(result) + "\n"
        if args.output:
            args.output.write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text)
    except (DeclarationError, OSError, UnicodeError) as exc:
        sys.stderr.write(f"iron-line: {exc}\n")
        return 2
    return 0
