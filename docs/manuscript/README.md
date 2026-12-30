# Iron Line manuscript

The manuscript describes how Iron compares recorded recovery episodes against
the targets and conditions of a declared scenario. The worked examples use
synthetic data, including unfavorable and incomplete episodes.

1. [Abstract](00-abstract.md)
2. [Introduction and placement](01-introduction.md)
3. [Method and comparison rules](02-method.md)
4. [Worked examples and boundary variations](03-examples.md)
5. [Content custody and limitations](04-custody-and-limits.md)
6. [Conclusion](05-conclusion.md)
7. [References](99-references.md)

Source candidate version 2026.12.29 (December 29, 2026) links the
disclosure-reviewed synthetic SVG plates in `figures/` so a clean checkout
resolves the cover and comparison figure without running the builder. Those
tracked SVGs are exact builder output for `data/examples/recovery.json` at
`2026-10-20`; no native report, registry, PNG, or provenance file is committed.
The December 10, 2026 working paper edition (software 0.2.1) retains its
edition DOI `10.5281/zenodo.25069693`; the 2026.12.29 development candidate has no assigned DOI.
[Configuration](config.yaml) controls the edition, cover, and ordered `files`
list. [Bibliography](references.bib) and [preamble](preamble.md) provide the
sources and document layout. Rebuilding full-resolution PNGs in
`output/figures` remains part of publication preparation; build and validate
the PDF, HTML, and EPUB with the pinned Template steps. [Native figures](../publication.md#figures) · [Build and validation](../publication.md#manuscript)

## Repository-standard validation

The ordered `files` list in [config.yaml](config.yaml) enumerates the existing
hyphen-named section sources above (`00-abstract.md` through
`99-references.md`) in reading order. These files remain the canonical
manuscript sources hydrated for the pinned Template pipeline; `preamble.md` is
retained as layout metadata rather than a listed section. The adopter's
underscore-named skeleton sections were removed because they duplicated these
sources; no placeholder tokens were introduced.

Validate and render the standalone sources offline with:

```bash
python scripts/render_manuscript.py --root . --formats md,html
python scripts/render_manuscript.py --root . --check
```

Rendered output is written under the ignored `output/manuscript/` directory
with a deterministic `render_manifest.json`; see
[the manuscript rendering guide](../guides/manuscript-rendering.md).
