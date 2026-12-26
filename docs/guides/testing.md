# Testing

## Layout

```text
tests/
├── test_recovery.py            consumer-visible comparisons, intake, archive, replay, envelope
├── test_boundaries.py          typed intake and hostile archive boundaries
├── test_cli.py                 CLI round trips and strict input rejection
├── test_figures.py             JSON/XML text domains, SVG and real librsvg rasterization
├── test_packaging.py           packaging pins, py.typed, tracked manuscript SVG plates
└── test_binding_declaration.py Line Set binding declaration matches the registry
```

Tests use real files, the bundled synthetic declaration in
`data/examples/`, or crafted temporary fixtures. Conformance-critical paths
are not mocked.

## Run

```bash
uv sync --locked --extra dev --python 3.14
uv run --no-sync python -m pytest
```

The offline repository-standard check scripts use PyYAML and `tomllib`, so run
them on Python 3.11+ (CI uses 3.14); the native test matrix covers Python
3.10–3.15. The pytest configuration in `pyproject.toml` enables
branch-inclusive coverage for `iron_line` with `fail_under = 90`. For quicker
iteration without coverage collection use
`uv run --no-sync python -m pytest --no-cov`.

Figure tests that rasterize PNGs require real `rsvg-convert` from librsvg
(`brew install librsvg` on macOS or `apt-get install librsvg2-bin` on
Debian/Ubuntu). When the renderer is unavailable the raster test is skipped
locally; CI's dedicated `figures` job installs librsvg and fails if any
real-renderer test is skipped.

## Lint, typing, and packaging

```bash
uv run --no-sync python -m ruff check src tests scripts
uv run --no-sync python -m ruff format --check src tests scripts
uv run --no-sync python -m mypy src/iron_line
uv run --no-sync python -m build --no-isolation
uv run --no-sync python scripts/check_build_reproducibility.py
```

See [../verification.md](../verification.md) for distribution checks against
independently installed wheel and sdist environments.

## CI

`.github/workflows/ci.yml` pins every action to a reviewed commit SHA and runs:

1. `native` on Python 3.10–3.15: locked uv sync, ruff check/format, mypy,
   build, reproducibility check, pytest, independent wheel/sdist distribution
   checks, and installed-wheel typing.
2. `figures` on Python 3.10 with real librsvg rendering and a no-skip guard for
   `tests/test_figures.py`.
3. `standard` on Python 3.14: version check, generated API-index check,
   manuscript validate/render/check, docxology standard compliance audit, and
   the native test suite (`--no-cov`; the native matrix owns coverage).

Required checks must be green on the exact candidate commit; do not bypass
failing gates. Keep tests deterministic, offline, and honest about provenance;
never fabricate reports, receipts, or images.
