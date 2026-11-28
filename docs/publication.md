# Native artifacts and publication

## Figures

After installing this package, run from the repository root:

```sh
python -m iron_line.figures data/examples/recovery.json --as-of 2026-10-20 --output-dir output/figures --png
```

This invokes the single native evaluator, writes its complete report as `iron-figure-report.json`, and builds deterministic `iron-line-cover.svg` and `iron-episode-comparisons.svg`. The cover is explicitly symbolic, not a measured result. Episode text displays the entire supplied scenario/episode vector, not a favorable selected example. Generic captions do not classify caller data as synthetic or observed; the bundled teaching declaration is separately identified as synthetic. Scenario/exercise IDs use reversible quoted JSON strings, with all whitespace escaped and literal backslashes distinguished. Visual soft wrapping does not change the native IDs; registry alt text retains their unwrapped display strings. XML-forbidden raw displayed text is rejected before escaping or wrapping, including vertical tab and form feed. Figure registry schema `2.0` records labels, title, caption, alt text, content hashes, report reference and native registry identity, with a coherent cover binding. Plate basenames start `iron-` to avoid collisions in an omnibus.

PNG production requires actual `rsvg-convert` from librsvg. Install with `brew install librsvg` on macOS or `apt-get install librsvg2-bin` on Debian/Ubuntu, or set `IRON_LINE_RSVG_CONVERT` to the intended executable. `--png` renders every plate; missing/failed rendering is an error, not a fabricated image. Each sidecar records renderer executable/version/hash, platform/Python, locale/fontconfig environment, available font inventory hash, builder/core hashes, report/registry identities, and SVG/PNG hashes. A font inventory hash is not bundled fonts; matching renderer, libraries, fonts and environment remain the reproduction boundary.

The programmatic API is `iron_line.figures.build_all(output_dir, declaration=..., as_of=...)`, `build_png(output_dir, figure_id)`, and `build_cover_png(output_dir)`. Build SVGs first. Before resolving or invoking the renderer, rasterization reproduces the retained complete report under the current native contract, derives the complete deterministic registry and every SVG from it, and rejects any discrepancy. Top-level and per-entry report identities, native registry identity, review date, cover binding, captions, alt text, and source bytes must all correspond; updating an SVG hash alone cannot admit a different source. The same pure figure projection serves generation and validation; it is not another evaluator. Mixed SVG/PNG registries and repeated rasterization are supported: registered raster filename, format, byte count and sidecar path must match the builder's output shape, with byte count checked against the retained PNG. This check does not authenticate an earlier renderer receipt or its environment; each new render records its own actual provenance. Old figures produced by a different package/registry/projection must be regenerated from their retained declaration with the intended producer, not relabeled. The returned registry describes emitted files, not a drill or authenticated observation.

## Manuscript

The [manuscript index](manuscript/README.md) lists the sections in reading order. The manuscript configuration enables PDF, HTML, and EPUB in `en-US` and binds the real native PNG cover. Generate the native figures first, then run the pinned template from a separate checkout. Install its [system prerequisites](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/START_HERE.md#step-0-install-prerequisites) and put a `pandoc-crossref` binary built for your Pandoc version on `PATH`.

Run from the Iron project root.

```sh
project_checkout="$(pwd -P)"
render_parent="$(mktemp -d)"
git clone https://github.com/docxology/template.git "$render_parent/template"
cd "$render_parent/template"
git checkout --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
uv sync --locked
mkdir -p projects/working
ln -s "$project_checkout" projects/working/iron_line
uv run --no-sync python scripts/pipeline/stage_03_render.py --project working/iron_line
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project working/iron_line
```

Open `output/pdf/iron_line_combined.pdf`, `output/web/index.html`, and `output/epub/iron_line_combined.epub` in the Iron checkout. Retain `output/reports/validation_report.json` and `output/reports/rendered_provenance.json` with the local build artifacts.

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

PRIVATE source edition **0.2.0**, dated November 9, 2026. Cite inspected source
by authorized access at <https://github.com/docxology/iron_line> with its
version and exact revision. Source, GitHub Release, native qualification,
rendered manuscript, and any deposit require separate evidence.
The completed **0.1.0** private GitHub Release had no new DOI/deposit.
Its actual local qualification passed; hosted native/figure jobs did not start
because of Actions budget. These prior facts do not qualify this source
edition or establish hosted success. Source ZIP, standalone rendered manuscript,
and any PRIVATE omnibus remain separate objects with separate evidence.

Iron is private. Parent-owned real Git custody/source capture, final disclosure review, canonical source pins, admission, tags and GitHub Release creation must use the approved governed workflow. Preserve every existing historical source/tag/edition. Do not disclose private source revisions, paths, receipts, reports or restricted records in public Main/Witness. Only separately approved synthetic envelope exports may enter public contexts.

Before an authorized Iron GitHub Release, conclusively inspect repository hooks. This private repository has no authority for new deposit automation; an unexpected or inconclusive hook state blocks its Release. The owner's November 8, 2026 approval of existing public siblings' automatic Zenodo publication does not authorize disclosing Iron. No PyPI publication or guessed DOI is permitted. A version, source CI file, or manuscript date is not publication evidence; release notes must distinguish actual gate/render receipts from expected behavior and retain failures.
