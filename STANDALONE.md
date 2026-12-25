# Standalone operation

Iron needs Python >=3.10 and the standard library at runtime; installation does not require any line-family repository, network reference fetching, or manuscript renderer.

```sh
python -m venv .venv
.venv/bin/python -m pip install '.[dev]'
.venv/bin/python -m iron_line report data/examples/recovery.json --as-of 2026-10-20 --output iron-report.json
.venv/bin/python -m iron_line archive data/examples/recovery.json --as-of 2026-10-20 --output iron-archive.json
.venv/bin/python -m iron_line replay iron-archive.json --output iron-replayed-report.json
.venv/bin/python -m iron_line envelope data/examples/recovery.json --as-of 2026-10-20 --output iron-envelope.json
```

Envelope references may be supplied with repeated `--source-snapshot-ref` arguments. They are declarations, not authenticators. Empty references are allowed for explicitly disclosure-reviewed synthetic exports. The included examples are synthetic; any actual publication must separately approve disclosure. There is no success override option or best-run selector.

`report`, `archive`, and `envelope` consume declarations, not arbitrary reports. `replay` consumes an archive and uses its saved review date. Output is canonical JSON plus a newline. CLI findings return 0 even for missed targets; malformed strict JSON, incompatible contracts, and I/O failures return 2 with stderr and no result. argparse usage errors also return 2.

For real data, declare a bounded disruption and acceptable restored condition, compute `Scenario.digest` from the entire scenario, and bind each exercise to that digest plus exact procedure and environment identities. The caller must retain and review the actual source records; Iron never fetches them. Never reuse an earlier exercise digest after modifying targets or outcomes.

The typed API is documented in [docs/api.md](docs/api.md). Input and archive formats are described in [docs/schema.md](docs/schema.md) and [docs/archive.md](docs/archive.md). Generating figures is optional and uses a real external renderer, not a runtime package dependency.

Native verification recipes:

```sh
.venv/bin/python -m pytest
.venv/bin/python -m build --no-isolation
.venv/bin/python scripts/check_build_reproducibility.py
.venv/bin/python -m pip install --force-reinstall --no-deps dist/*.whl
.venv/bin/iron-line --version
.venv/bin/python -m iron_line.figures data/examples/recovery.json --as-of 2026-10-20 --png
```

These commands are reproducible instructions, not receipts. The development extra pins `setuptools==84.2.1` for `--no-isolation` builds, and the genuine `uv.lock` resolves the optional development tools; `uv sync --locked --extra dev` installs them without runtime dependencies. Synthetic report/archive/replay/envelope outputs and real librsvg figures live under the ignored `output/` directory; tracked clean-checkout manuscript SVG plates live under `docs/manuscript/figures/`. Qualification receipts are private; neither generated examples nor local gates establish observed recovery, hosted CI, rendered manuscripts, or publication.
