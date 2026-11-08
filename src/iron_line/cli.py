"""Thin strict-JSON CLI; findings are data, not exit-code certification."""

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


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="iron-line",
        description="Compare every recorded recovery episode to its exact scenario.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("report", "archive", "envelope", "replay"):
        command = commands.add_parser(name)
        command.add_argument("input", type=Path)
        command.add_argument("--output", type=Path)
        if name != "replay":
            command.add_argument(
                "--as-of", required=True, help="Exact YYYY-MM-DD; no implicit today"
            )
        if name == "envelope":
            command.add_argument("--source-snapshot-ref", action="append", default=[])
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
