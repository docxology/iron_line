# Manuscript rendering

Iron Line keeps its manuscript sources under `docs/manuscript/` so the paper is
versioned with the code and can be validated and rendered offline.

## Source layout

```text
docs/manuscript/
├── README.md                    build instructions and section order
├── config.yaml                  paper metadata, publication facts, ordered files
├── references.bib               BibTeX bibliography
├── preamble.md                  layout metadata for the pinned Template pipeline
├── 00-abstract.md               sections listed in config.yaml `files`
├── 01-introduction.md
├── 02-method.md
├── 03-examples.md
├── 04-custody-and-limits.md
├── 05-conclusion.md
├── 99-references.md
└── figures/
    ├── README.md
    ├── iron-line-cover.svg
    └── iron-episode-comparisons.svg
```

`docs/manuscript/config.yaml` declares `paper.title` and `paper.version`
(`2026.12.29`), non-empty `authors`, publication facts (development version 2026.12.29 has no DOI;
the working-paper edition DOI belongs to 0.2.1), render formats, and the
ordered `files` list. The tracked SVG plates are exact disclosure-reviewed
builder output for `data/examples/recovery.json` at `2026-10-20`; no native
report, registry, PNG, or provenance sidecar is tracked under
`docs/manuscript/`.

## Equivalence with the hydrated template sources

The existing hyphen-named section files (`00-abstract.md` through
`99-references.md`) are the canonical manuscript sources hydrated for the
pinned `docxology/template` pipeline. The `files` list enumerates these same
files in reading order and `preamble.md` remains separate layout metadata, so
the standalone renderer concatenates the same ordered content without renaming,
rewriting, or hydrating new placeholders. The additive adopter initially
created underscore-named skeleton sections (`00_abstract.md`, …,
`99_references.md`); those duplicates were removed because they carried no
repository-specific facts and mirrored the canonical sections. No unresolved
`{{token}}` or `<<TOKEN>>` placeholders remain.

## Validate

```bash
uv run --no-sync python scripts/render_manuscript.py --root . --validate-only
```

Validation checks the directory, README, bibliography, config mapping,
`paper.title`, `paper.version`, non-empty `authors`, ordered `files`, section
existence and non-empty content, path confinement to `docs/manuscript/`,
absence of unresolved placeholders, and presence of `figures/`.

## Render

```bash
uv run --no-sync python scripts/render_manuscript.py --root . --formats md,html
```

Outputs under the ignored `output/manuscript/` directory:

- `_combined_manuscript.md` — ordered concatenation of listed sections
- `manuscript.html` — standalone HTML (Pandoc when installed, built-in
  deterministic fallback otherwise)
- `manuscript.pdf` — only when `--formats` requests it and Pandoc + XeLaTeX are
  installed; otherwise recorded under `skipped` in the manifest
- `render_manifest.json` — schema, title, version, SHA-256 digests of config,
  bibliography, section sources, and rendered outputs, plus renderer names

`SOURCE_DATE_EPOCH` is fixed to `2026-12-25T00:00:00Z` for reproducible PDF
metadata. Re-running on unchanged sources produces identical Markdown/HTML
hashes.

## Verify rendered output

```bash
uv run --no-sync python scripts/render_manuscript.py --root . --check
```

`--check` validates sources and verifies that the render manifest's source and
output digests still match the files on disk. It fails if a listed section
changed after the last render, if an output is missing, or if the manifest is
absent.

## Full publication build

The standalone repository-standard renderer above is not the full publication
pipeline. Final PDF/HTML/EPUB publication uses the pinned Template steps,
figure provenance, and disclosure review described in
[the publication guide](../publication.md#manuscript). Rendered files are never
hand-edited; fix sources and re-render. Do not publish rendered output from
private repositories.
