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

Source candidate version 0.2.2 (December 24, 2026) links the
disclosure-reviewed synthetic SVG plates in `figures/` so a clean checkout
resolves the cover and comparison figure without running the builder. Those
tracked SVGs are exact builder output for `data/examples/recovery.json` at
`2026-10-20`; no native report, registry, PNG, or provenance file is committed.
The December 10, 2026 working paper edition (software 0.2.1) retains its
edition DOI `10.5281/zenodo.25069693`; the 0.2.2 candidate has no assigned DOI.
[Configuration](config.yaml) controls the edition and cover.
[Bibliography](references.bib) and [preamble](preamble.md) provide the sources
and document layout. Rebuilding full-resolution PNGs in `output/figures` remains
part of publication preparation; build and validate the PDF, HTML, and EPUB with
the pinned Template steps. [Native figures](../publication.md#figures) · [Build and validation](../publication.md#manuscript)
