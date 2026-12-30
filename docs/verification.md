# Verification — Iron Line

This page records the exact reproducible commands for `docxology/iron_line` at
version `2026.12.29` and what each check proves. Run all commands from the
repository root with the development extra installed:

```bash
uv sync --locked --extra dev --python 3.14   # CI standard job; package tests cover 3.10–3.15
```

The package itself supports Python 3.10–3.15. The offline repository-standard
scripts use PyYAML and the standard-library `tomllib`, so run those scripts on
Python 3.11+ (CI runs them on 3.14); PyYAML is required by the check scripts
and is not a runtime dependency of `iron_line`.

## Native source gates

| Command | Proves |
| --- | --- |
| `uv run --no-sync python -m ruff check src tests scripts` | Static lint rules pass across source, tests, and check scripts |
| `uv run --no-sync python -m ruff format --check src tests scripts` | Source, tests, and scripts match the configured formatting |
| `uv run --no-sync python -m mypy src/iron_line` | Public type annotations and package type consistency check |
| `uv run --no-sync python -m pytest` | Full native test suite passes with branch-inclusive coverage >=90% (pytest addopts include `--cov=iron_line --cov-branch --cov-report=term-missing`) |
| `uv run --no-sync python -m build --no-isolation` | Wheel and sdist build with the pinned setuptools backend |
| `uv run --no-sync python scripts/check_build_reproducibility.py` | Two clean builds produce identical wheel bytes and identical sdist member contents |
| `uv run --no-sync python scripts/check_distribution.py data/examples/recovery.json` | An independently installed wheel or sdist exposes the `iron-line` entry point, PEP 561 `py.typed`, worked episode vector, replay bytes, envelope reference, and strict JSON rejection |
| `uv run --no-sync python -m mypy --python-executable <installed-python>/bin/python scripts/check_typing.py` | Installed wheel distribution ships working type information |

Real figure rasterization requires `rsvg-convert` from librsvg
(`brew install librsvg` or `apt-get install librsvg2-bin`). CI runs the
real-renderer `tests/test_figures.py` job and fails if any real-renderer test is
skipped.

## Repository-standard checks

| Command | Proves |
| --- | --- |
| `uv run --no-sync python scripts/check_versioning.py --root .` | Version `2026.12.29` uses CalVer and agrees across `pyproject.toml`, `src/iron_line/__init__.py` `__version__`, `CITATION.cff`, and the latest numbered `CHANGELOG.md` heading; required CITATION fields exist; warns when `Unreleased` is absent |
| `uv run --no-sync python scripts/build_api_docs.py --check` | `docs/api/index.md` exactly matches the AST-generated public API index for `src/iron_line/` (no hand edits or drift) |
| `uv run --no-sync python scripts/render_manuscript.py --root . --validate-only` | `docs/manuscript/` has README, bibliography, config mapping, title/version/authors/publication, ordered `files` list, every listed section present and non-empty, paths confined, and no unresolved placeholders |
| `uv run --no-sync python scripts/render_manuscript.py --root . --formats md,html` | Manuscript renders deterministically offline into ignored `output/manuscript/` with `render_manifest.json` SHA-256 digests |
| `uv run --no-sync python scripts/render_manuscript.py --root . --check` | Sources and rendered outputs still match every digest in `output/manuscript/render_manifest.json` |
| `uv run --no-sync python scripts/check_compliance.py --root .` | All required checks of the docxology public-repository standard pass and recommended checks are reported |

`./run.sh all` runs version, API check, manuscript render/check, compliance,
and pytest. Individual targets are listed by `./run.sh help`; `./run.sh lint`
and `./run.sh typecheck` cover ruff and mypy.

## CI

`.github/workflows/ci.yml` pins every GitHub Action to a reviewed commit SHA
and runs:

- the `native` matrix on Python 3.10–3.15 with locked uv sync, lint, typing,
  build, reproducibility check, pytest, independent wheel/sdist distribution
  checks, and installed-wheel typing;
- the `figures` job with real librsvg rendering and a no-skip guard on
  `tests/test_figures.py`;
- the `standard` job on Python 3.14 running version, generated API index,
  manuscript validate/render/check, standard compliance, and the native test
  suite (`--no-cov`; the `native` matrix owns the coverage gate).

## Expected results (v2026.12.29)

- `check_versioning`: exits 0, reports `version=2026.12.29` with all checks passing.
- `build_api_docs --check`: prints `docs/api/index.md is current` and exits 0.
- `render_manuscript`: writes `_combined_manuscript.md`, `manuscript.html`, and
  `render_manifest.json` under `output/manuscript/`; PDF is skipped only when
  Pandoc and XeLaTeX are unavailable and is recorded under `skipped`.
- `render_manuscript --check`: all source and output digest checks pass.
- `check_compliance`: required checks all pass; recommended checks pass after
  local manuscript rendering (the render output is intentionally gitignored).
- `pytest`: all tests pass with branch-inclusive coverage at or above the 90%
  `fail_under` gate.

## What is not claimed

- The repository-standard checker verifies structure, documentation, version
  alignment, manuscript sources/rendering, API-index freshness, tests, and CI
  wiring; it does not independently validate scientific claims or external
  authority.
- The standalone `render_manuscript.py` render manifest is not the full pinned
  `docxology/template` PDF/HTML/EPUB publication build described in
  [publication.md](publication.md); see that guide for final publication
  preparation.
- Passing these checks is repository hygiene, not recovery certification and
  not a claim about observed exercises, recovery performance, or compliance
  with any external framework.

## Local validation record (2026-12-26 repository-standard validation)

Environment: Python 3.14.10 with the locked development environment
(`uv sync --locked --extra dev --python 3.14`), after rendering
`docs/manuscript/` locally.

| Command | Result |
| --- | --- |
| `uv run --no-sync python -m ruff check src tests scripts` | passed |
| `uv run --no-sync python -m ruff format --check src tests scripts` | passed |
| `uv run --no-sync python -m mypy src/iron_line` | passed (`Success: no issues found in 5 source files`) |
| `uv run --no-sync python -m pytest` | 146 passed; branch-inclusive coverage 98.05% (>=90% gate) |
| `uv run --no-sync python scripts/check_versioning.py --root .` | passed; entries 0.2.2 aligned across pyproject, package, CITATION, CHANGELOG |
| `uv run --no-sync python scripts/build_api_docs.py --check` | passed (`docs/api/index.md is current`) |
| `uv run --no-sync python scripts/render_manuscript.py --root . --validate-only` | passed; 7 sections, no placeholders |
| `uv run --no-sync python scripts/render_manuscript.py --root . --formats md,html` then `--check` | passed; manifest digests verified |
| `uv run --no-sync python scripts/check_compliance.py --root .` | required 49/49 passed, recommended 12/12 passed, 0 warnings |
| `uv run --no-sync python -m build --no-isolation` | wheel and sdist built |
| `uv run --no-sync python scripts/check_build_reproducibility.py` | identical wheel bytes; identical sdist member contents |
