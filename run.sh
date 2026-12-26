#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
uv run --no-sync python -m ruff check src tests scripts
uv run --no-sync python -m ruff format --check src tests scripts
uv run --no-sync python -m mypy src/iron_line
uv run --no-sync python -m pytest
