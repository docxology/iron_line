"""Exercise a noneditable installed Iron distribution outside the source tree."""

import argparse
import hashlib
from importlib.metadata import version
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig
from tempfile import TemporaryDirectory


def _installed_under_prefix(origin: Path, prefix: Path) -> bool:
    """Compare resolved paths so symlinked temporary roots (macOS /tmp) work."""
    return Path(origin).resolve().is_relative_to(Path(prefix).resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path, help="path to data/examples/recovery.json")
    fixture = parser.parse_args().fixture.resolve(strict=True)
    module = find_spec("iron_line")
    assert (
        module and module.origin and _installed_under_prefix(Path(module.origin), Path(sys.prefix))
    )
    assert (Path(module.origin).resolve().parent / "py.typed").is_file()
    cli = shutil.which("iron-line", path=sysconfig.get_path("scripts"))
    assert cli, "the distribution must install the iron-line entry point"

    with TemporaryDirectory(prefix="iron-installed-") as directory:
        cwd = Path(directory)

        def run(*args, check=True):
            return subprocess.run([cli, *args], cwd=cwd, capture_output=True, check=check)

        package_version = version("iron-line")
        assert run("--version").stdout.decode().strip() == package_version
        common = (str(fixture), "--as-of", "2026-10-20")
        report_bytes = run("report", *common).stdout
        report = json.loads(report_bytes)
        episodes = report["scenarios"][0]["episodes"]
        assert [episode["status"] for episode in episodes] == [
            "IRON_TARGET_MISSED",
            "IRON_WITHIN_DECLARED_TARGETS",
        ]
        assert [
            episode["comparisons"]["restore"]["over_limit_seconds"] for episode in episodes
        ] == [
            600,
            -600,
        ]

        run("archive", *common, "--output", "archive.json")
        assert run("replay", "archive.json").stdout == report_bytes
        envelope_bytes = run("envelope", *common).stdout
        envelope = json.loads(envelope_bytes)
        assert report_bytes.endswith(b"\n") and envelope_bytes.endswith(b"\n")
        assert envelope["schema_version"] == "line.report-envelope/1.0"
        assert envelope["report_ref"] == hashlib.sha256(report_bytes[:-1]).hexdigest()
        assert envelope["native_status"] == {
            field: report[field]
            for field in ("read_state", "scenarios", "unassigned_exercises", "intake")
        }
        assert envelope["source_snapshot_refs"] == []
        assert envelope["scope_and_nonclaims"] == report["scope_and_nonclaims"]

        malformed = cwd / "duplicate.json"
        malformed.write_bytes(b'{"schema_version":"iron.declaration/1.0","schema_version":null}')
        rejected = run("report", str(malformed), "--as-of", "2026-10-20", check=False)
        assert rejected.returncode == 2 and not rejected.stdout
        assert b"duplicate" in rejected.stderr
        print(f"iron-line {package_version} | {sys.version.split()[0]} | {module.origin}")
        print(f"report SHA-256 {hashlib.sha256(report_bytes).hexdigest()}")
        print(f"envelope SHA-256 {hashlib.sha256(envelope_bytes).hexdigest()}")


if __name__ == "__main__":
    main()
