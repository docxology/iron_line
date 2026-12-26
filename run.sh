#!/usr/bin/env bash
# Convenience entry point for Iron Line native and repository-standard checks.
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"

usage() {
  cat <<'EOF'
Usage: ./run.sh <command>

Commands:
  validate      Validate docs/manuscript/ sources
  render        Render docs/manuscript/ to Markdown and HTML
  manuscript    Verify the rendered manuscript manifest
  api           Regenerate docs/api/index.md
  api-check     Verify docs/api/index.md is current
  version       Check version consistency across metadata files
  compliance    Audit this repository against the public standard
  lint          Run ruff check and format check
  typecheck     Run mypy over src/iron_line
  test          Run the test suite (pytest)
  all           Run version, api-check, manuscript render/check, compliance, and tests
EOF
}

cmd="${1:-all}"
case "$cmd" in
  validate)    "$PY" scripts/render_manuscript.py --root . --validate-only ;;
  render)      "$PY" scripts/render_manuscript.py --root . --formats md,html ;;
  manuscript)  "$PY" scripts/render_manuscript.py --root . --check ;;
  api)         "$PY" scripts/build_api_docs.py --write ;;
  api-check)   "$PY" scripts/build_api_docs.py --check ;;
  version)     "$PY" scripts/check_versioning.py --root . ;;
  compliance)  "$PY" scripts/check_compliance.py --root . ;;
  lint)        "$PY" -m ruff check src tests scripts && "$PY" -m ruff format --check src tests scripts ;;
  typecheck)   "$PY" -m mypy src/iron_line ;;
  test)        "$PY" -m pytest -q ;;
  all)
    "$PY" scripts/check_versioning.py --root .
    "$PY" scripts/build_api_docs.py --check
    "$PY" scripts/render_manuscript.py --root . --formats md,html
    "$PY" scripts/render_manuscript.py --root . --check
    "$PY" scripts/check_compliance.py --root .
    "$PY" -m pytest -q
    ;;
  -h|--help|help) usage ;;
  *) echo "unknown command: $cmd" >&2; usage >&2; exit 2 ;;
esac
