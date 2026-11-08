# Native artifacts and publication

## Figures

After installing this package, run from the repository root:

```sh
python -m iron_line.figures data/examples/recovery.json --as-of 2026-10-20 --output-dir output/figures --png
```

This invokes the single native evaluator, writes its complete report as `iron-figure-report.json`, and builds deterministic `iron-line-cover.svg` and `iron-episode-comparisons.svg`. The cover is explicitly symbolic, not a measured result. Episode text displays the entire supplied scenario/episode vector, not a favorable selected example. Figure registry schema `2.0` records labels, title, caption, alt text, content hashes, report reference and native registry identity, with a coherent cover binding. Plate basenames start `iron-` to avoid collisions in an omnibus.

PNG production requires actual `rsvg-convert` from librsvg. Install with `brew install librsvg` on macOS or `apt-get install librsvg2-bin` on Debian/Ubuntu, or set `IRON_LINE_RSVG_CONVERT` to the intended executable. `--png` renders every plate; missing/failed rendering is an error, not a fabricated image. Each sidecar records renderer executable/version/hash, platform/Python, locale/fontconfig environment, available font inventory hash, builder/core hashes, report/registry identities, and SVG/PNG hashes. A font inventory hash is not bundled fonts; matching renderer, libraries, fonts and environment remain the reproduction boundary.

The programmatic API is `iron_line.figures.build_all(output_dir, declaration=..., as_of=...)`, `build_png(output_dir, figure_id)`, and `build_cover_png(output_dir)`. Build SVGs first. Registering an altered SVG fails at rasterization. The returned registry describes the emitted files, not a drill or authenticated observation.

## Manuscript

The complete manuscript is under `docs/manuscript/`. Its configuration follows the existing native template-compatible `paper/authors/render/metadata` structure, enables PDF/HTML/EPUB, uses `en-US`, and binds the real native PNG cover. Generate the native figures first. Use the parent-authorized read-only export of the verified template renderer, with this repository as the input, without changing an active template checkout. The exact supported renderer command and engine revision must be discovered from that export, then recorded with dependencies, commands, outputs and checksums. A guessed CLI is not supplied as if verified.

Inspect all three actual formats, cover and accessible figures; check that unfavorable and favorable episodes both appear, source links/DOI attribution remain correct, and no private source provenance leaks into a public artifact. The bibliography's DOI identifies NIST's cited source, not Iron. Rendering failures block artifact publication; do not patch a global engine or silently disable EPUB.

## Final native gates and package

Source CI defines Python 3.10–3.15 test/build/install gates with read-only repository permissions. Local final recipes are:

```sh
python -m pip install '.[dev]'
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy src/iron_line
python -m pytest
python -m build
python -m pip install --force-reinstall --no-deps dist/*.whl
iron-line --version
iron-line report data/examples/recovery.json --as-of 2026-10-20
iron-line archive data/examples/recovery.json --as-of 2026-10-20 --output iron-archive.json
iron-line replay iron-archive.json
iron-line envelope data/examples/recovery.json --as-of 2026-10-20 --output iron-envelope.json
```

The genuine `uv.lock` records development dependency resolution; `uv sync --locked --extra dev` reproduces that environment. Native generation retains the synthetic report, archive, replayed report and envelope under `output/`, with real SVG/PNG assets and raster provenance under `output/figures/`. Private source-bound qualification receipts distinguish actual local execution from these reusable recipes. Neither local qualification nor a source CI definition proves hosted CI, rendered manuscripts, or publication.

## Private custody and release

Iron is private. Parent-owned real Git custody/source capture, final disclosure review, canonical source pins, admission, tags and GitHub Release creation must use the approved governed workflow. Preserve every existing historical source/tag/edition. Do not disclose private source revisions, paths, receipts, reports or restricted records in public Main/Witness. Only separately approved synthetic envelope exports may enter public contexts.

Before an authorized Iron GitHub Release, conclusively inspect repository hooks. This private repository has no authority for new deposit automation; an unexpected or inconclusive hook state blocks its Release. The owner's November 8, 2026 approval of existing public siblings' automatic Zenodo publication does not authorize disclosing Iron. No PyPI publication or guessed DOI is permitted. A version, source CI file, or manuscript date is not publication evidence; release notes must distinguish actual gate/render receipts from expected behavior and retain failures.
