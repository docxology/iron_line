# Getting started

Iron Line compares recorded recovery exercises with a declared scenario, its
targets, and required outcomes. It returns a JSON report retaining every
episode, including misses, incomplete material, and aged or mismatched records.
It does not establish recovery, uptime, or permission; see
[the nonclaims](../nonclaims.md).

## Install and quickstart

Requires Python 3.10 or newer; there are no runtime dependencies.

```bash
git clone https://github.com/docxology/iron_line.git
cd iron_line
python -m venv .venv
. .venv/bin/activate
python -m pip install .
iron-line report data/examples/recovery.json --as-of 2026-10-20
iron-line archive data/examples/recovery.json --as-of 2026-10-20 --output iron-archive.json
iron-line replay iron-archive.json
iron-line envelope data/examples/recovery.json --as-of 2026-10-20 --output iron-envelope.json
```

The same interface is available as `python -m iron_line`. Dates are mandatory
exact calendar dates; exit 0 means a report was emitted (including adverse
findings), and exit 2 means input, configuration, or I/O rejection. More
recipes are in [STANDALONE.md](../../STANDALONE.md).

## Development setup

```bash
uv sync --locked --extra dev --python 3.14
```

Or with a virtual environment: `python -m pip install -e ".[dev]"`. The
development extra installs pytest, coverage, ruff, mypy, build, pinned
setuptools, and PyYAML (for the offline standard check scripts); none of these
is a runtime dependency. Use Python 3.11+ for those check scripts because they
use `tomllib`; the package itself supports Python 3.10–3.15 and CI runs the
standard checks on Python 3.14.

## Run the checks

```bash
./run.sh all
```

or individually (see [../verification.md](../verification.md) for what each
proves):

```bash
uv run --no-sync python -m pytest
uv run --no-sync python -m ruff check src tests scripts
uv run --no-sync python -m ruff format --check src tests scripts
uv run --no-sync python -m mypy src/iron_line
uv run --no-sync python scripts/check_versioning.py --root .
uv run --no-sync python scripts/build_api_docs.py --check
uv run --no-sync python scripts/render_manuscript.py --root . --formats md,html
uv run --no-sync python scripts/render_manuscript.py --root . --check
uv run --no-sync python scripts/check_compliance.py --root .
```

## Make your first change

1. Read [../repository-standard.md](../repository-standard.md),
   [AGENTS.md](../../AGENTS.md), and [CONTRIBUTING.md](../../CONTRIBUTING.md).
2. Edit code, docs, tests, manuscript, and `CHANGELOG.md` together; keep one
   evaluator in `src/iron_line/core.py` and preserve source boundaries.
3. Regenerate derived files (`scripts/build_api_docs.py --write` and
   `scripts/render_manuscript.py`) instead of editing them.
4. Re-run the checks above before opening a pull request.

## Where things live

- `src/iron_line/` — core evaluator, CLI, and native figure projection.
- `scripts/` — version, API-doc, manuscript, compliance, build, and
  distribution checks.
- `docs/` — documentation front door, guides, manuscript sources
  (`docs/manuscript/`), API reference (`docs/api/`), and release notes.
- `tests/` — pytest suite covering comparisons, boundaries, CLI, figures,
  packaging, and the binding declaration.
- `data/` — example declaration, schema, claim ledger, and binding declaration.
