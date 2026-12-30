# Native artifacts and publication

## Figures

After installing this package, run from the repository root:

```sh
python -m iron_line.figures data/examples/recovery.json --as-of 2026-10-20 --output-dir output/figures --png
```

This invokes the single native evaluator, writes its complete report as `iron-figure-report.json`, and builds deterministic `iron-line-cover.svg` and `iron-episode-comparisons.svg`. The cover shows the review pipeline and counts recorded primary findings in the supplied report. The comparison plate pairs each measurement with its limit and signed difference in seconds. Each episode has a separate panel with text labels for the primary finding and flags. The bundled declaration supplies the synthetic example; the renderer accepts other declarations through the same report projection. Scenario/exercise IDs use reversible quoted JSON strings, with all whitespace escaped and literal backslashes distinguished. Visual soft wrapping uses conservative glyph-width and East Asian width estimates so rendered lines stay inside their cards and the canvas grows vertically; it does not change the native IDs, and registry alt text retains their unwrapped display strings. XML-forbidden raw displayed text is rejected before escaping or wrapping, including vertical tab and form feed. Figure registry schema `2.0` records labels, title, caption, alt text, content hashes, report reference and native registry identity, with a coherent cover binding. Plate basenames start `iron-` to avoid collisions in an omnibus.

PNG production requires actual `rsvg-convert` from librsvg. Install with `brew install librsvg` on macOS or `apt-get install librsvg2-bin` on Debian/Ubuntu, or set `IRON_LINE_RSVG_CONVERT` to the intended executable. `--png` renders every plate; missing/failed rendering is an error, not a fabricated image. Each sidecar records renderer executable/version/hash, platform/Python, locale/fontconfig environment, available font inventory hash, builder/core hashes, report/registry identities, and SVG/PNG hashes. A font inventory hash is not bundled fonts; matching renderer, libraries, fonts and environment remain the reproduction boundary.

The programmatic API is `iron_line.figures.build_all(output_dir, declaration=..., as_of=...)`, `build_png(output_dir, figure_id)`, and `build_cover_png(output_dir)`. Build SVGs first. Before resolving or invoking the renderer, rasterization reproduces the retained complete report under the current native contract, derives the complete deterministic registry and every SVG from it, and rejects any discrepancy. Top-level and per-entry report identities, native registry identity, review date, cover binding, captions, alt text, and source bytes must all correspond; updating an SVG hash alone cannot admit a different source. The same pure figure projection serves generation and validation; it is not another evaluator. Mixed SVG/PNG registries and repeated rasterization are supported: registered raster filename, format, byte count and sidecar path must match the builder's output shape, with byte count checked against the retained PNG. This check does not authenticate an earlier renderer receipt or its environment; each new render records its own actual provenance. Old figures produced by a different package/registry/projection must be regenerated from their retained declaration with the intended producer, not relabeled. The returned registry describes emitted files, not a drill or authenticated observation. `build_all` replaces the owned SVG/report/registry set, removes builder-owned `.png` and `.provenance.json` files left by earlier builds, and invalidates the registry and owned rasters if emission fails; unrelated caller files are left untouched.

## Manuscript

The [manuscript index](manuscript/README.md) lists the sections in reading order. The manuscript configuration enables PDF, HTML, and EPUB in `en-US`. Its disclosure-reviewed synthetic SVG cover and comparison plate are tracked in `docs/manuscript/figures/` as exact builder output for `data/examples/recovery.json` at `2026-10-20`, so a clean checkout resolves them without running the builder; no native report, registry, PNG, or provenance file is committed there. Generate the native figures with `--png` when full-resolution rasters are wanted for publication, then run the pinned template from a separate checkout. Install its [system prerequisites](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/START_HERE.md#step-0-install-prerequisites) and put a `pandoc-crossref` binary built for your Pandoc version on `PATH`.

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

Inspect the cover and accessible figures in all three formats. Check that both
worked episodes appear, the cover links to the publication series DOI, and the
abstract identifies the December 10, 2026 working paper edition DOI while
stating that the 2026.12.29 development candidate has no assigned DOI. The bibliography's DOIs
identify the cited NIST works. Screen public artifacts for private source
provenance and resolve rendering failures before publication.

## Final native gates and package

Source CI declares Python 3.10–3.15 with read-only repository permissions and
pins GitHub Actions to reviewed commit SHAs. The development extra pins
`setuptools==84.2.1`, so distributions build without build isolation; run
`uv lock` after changing dependency declarations and `uv lock --check` on the
regenerated lock. Run the authored native gates from a clean checkout with real
`rsvg-convert` on `PATH`. Record its version and the selected interpreter with
the results.

```sh
uv sync --locked --extra dev --python 3.15.2
uv run --no-sync python -m ruff check src tests scripts
uv run --no-sync python -m ruff format --check src tests scripts
uv run --no-sync python -m mypy src/iron_line
uv run --no-sync python -m pytest
uv run --no-sync python -m build --no-isolation
uv run --no-sync python scripts/check_build_reproducibility.py
```

Use independent environments for the wheel and sdist. The verifier uses the
installed entry point in a temporary directory, checks the worked episode
vector, compares replay to the report by byte, independently checks the envelope
reference and exercises strict JSON rejection.

```sh
install_root="$(mktemp -d)"
uv venv --python 3.15.2 "$install_root/wheel"
uv pip install --python "$install_root/wheel/bin/python" --no-deps dist/*.whl
"$install_root/wheel/bin/python" -I scripts/check_distribution.py data/examples/recovery.json
uv run --no-sync python -m mypy --python-executable "$install_root/wheel/bin/python" scripts/check_typing.py
uv venv --python 3.15.2 "$install_root/sdist"
uv pip install --python "$install_root/sdist/bin/python" --no-deps dist/*.tar.gz
"$install_root/sdist/bin/python" -I scripts/check_distribution.py data/examples/recovery.json
```

Repeat with the supported interpreter versions for the compatibility evidence.
Keep local native results, hosted jobs, rendered manuscripts and publication
receipts with their respective source identities.

## Source and release history

| Source version | GitHub publication UTC | Tagged commit | Uploaded assets |
| --- | --- | --- | --- |
| [v0.1.0](https://github.com/docxology/iron_line/releases/tag/v0.1.0) | November 9, 2026 at 03:12:35 | `b4f1a200e3d511fd144dbfb18ece05c8df10f29b` | 0 |
| [v0.2.0](https://github.com/docxology/iron_line/releases/tag/v0.2.0) | November 11, 2026 at 03:26:34 | `caca17e9f7a67bafe4cf7acc798a5a558365d159` | 0 |
| [v0.2.1](https://github.com/docxology/iron_line/releases/tag/v0.2.1) | December 10, 2026 at 20:39:54 | `2bebc84a924c2c759c65e9b3a7502cae77b20b7d` | 13 |
| [v0.2.2](https://github.com/docxology/iron_line/releases/tag/v0.2.2) | December 25, 2026 at 04:23:44 | `d638fe4759cf836cfc1c828d6f1199dd69ac035f` | 13 |

The v0.1.0 and v0.2.0 releases were issued while the repository was private;
v0.2.1 is the public December 10, 2026 edition. v0.2.2 is the corrective patch
release that ships the corrected `NOTICE` and archive correspondence checks.
Use the archived release notes for their changes and qualification, and the
exact producing version when replaying a historical archive.

The December 10, 2026 working paper edition uses software release
[tag v0.2.1](https://github.com/docxology/iron_line/releases/tag/v0.2.1); GitHub
records the publication timestamp and downloadable assets for that tag. Its
[edition DOI](https://doi.org/10.5281/zenodo.25069693) identifies the
[version record](https://zenodo.org/records/25069693), and its
[concept DOI](https://doi.org/10.5281/zenodo.25069692) identifies the series.
Software release **v0.2.2** is dated December 24, 2026; it has no assigned
DOI, and the recorded edition DOI remains `10.5281/zenodo.25069693` for the
December 10, 2026 working paper and v0.2.1.
Daniel Ari Friedman is the author and lists Active Inference Institute as his
affiliation. Authored prose and artwork carry CC BY 4.0 under
[LICENSE-CONTENT](../LICENSE-CONTENT). Code carries Apache-2.0 under
[LICENSE](../LICENSE). See [NOTICE](../NOTICE) for attribution.

The release review covers Git custody, exact source pins, disclosure, tags,
and release assets. Keep each historical tag and edition at its recorded
identity. Public Line Set and Witness updates use separately reviewed
synthetic envelope exports and public source references.

The published December 10, 2026 edition used a manual Zenodo deposit. For any
later edition, verify the release hooks before staging and resolve any
automation that could archive the same release. Record the actual local
qualification, hosted jobs, render results, and publication readback with the
corresponding exact source and assets.
