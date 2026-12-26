# Versioning and releases

## Scheme

Iron Line uses **Semantic Versioning** (`MAJOR.MINOR.PATCH`, optional
`-prerelease`/`+build`); the docxology checker also accepts calendar versioning
(`YYYY.MM.DD` with optional `.N`). The current version is **`0.2.2`**.

## Aligned version locations

| Location | Field |
| --- | --- |
| `pyproject.toml` | `[project].version` |
| `src/iron_line/__init__.py` | `__version__` |
| `CITATION.cff` | top-level `version:` |
| `CHANGELOG.md` | newest released heading (`## 0.2.2 · 2026-12-24`) |

The package root `__version__` is the single literal version imported by the
CLI, figures, and core evaluation policy. Check consistency with:

```bash
uv run --no-sync python scripts/check_versioning.py --root .
```

The checker also verifies `CITATION.cff` carries `title`, `authors`, `license`,
and `repository-code`, and that `CHANGELOG.md` keeps an `Unreleased` section.
Bump the version in all four locations together and add release notes under
`docs/releases/v<version>.md`.

## Changelog

`CHANGELOG.md` follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Keep `## [Unreleased]` at the top for pending changes; the newest released
heading must match the package version, and `Unreleased` is never treated as a
released version.

## Citation and DOI facts

- `CITATION.cff` carries title, type, author with ORCID, repository code,
  license, version `0.2.2`, date-released `2026-12-24`, abstract, and keywords.
- Software release **v0.2.2** (December 24, 2026) has **no assigned DOI**.
- The December 10, 2026 working-paper edition uses software release **v0.2.1**
  and DOI `10.5281/zenodo.25069693`; the series concept DOI is
  `10.5281/zenodo.25069692`. Those DOIs are retained for that edition and
  must never be attributed to 0.2.2.
- Never invent a DOI, PyPI publication claim, or Zenodo deposit. `CITATION.cff`
  records the v0.2.1 preferred-citation DOI under `preferred-citation` for the
  working paper while the software `version` remains `0.2.2`.

## Release checklist

1. Update code, docs, manuscript sources, data claim ledger, and tests.
2. Regenerate derived files:
   `uv run --no-sync python scripts/build_api_docs.py --write` and
   `uv run --no-sync python scripts/render_manuscript.py --root . --formats md,html`.
3. Align the version in `pyproject.toml`, `src/iron_line/__init__.py`,
   `CITATION.cff`, and `CHANGELOG.md`; move `Unreleased` entries into the new
   release heading.
4. Add `docs/releases/v<version>.md` with release highlights and validation
   evidence; run the checks in [../verification.md](../verification.md) and
   ensure CI is green on the exact candidate commit.
5. Only with explicit maintainer authorization: create a GitHub release, tag,
   Zenodo deposit, or PyPI publication. Never move or delete an existing tag,
   DOI, or genuine historical release bytes. Private repositories do not
   publish.

Historical releases and the pinned Template render steps are recorded in
[the publication guide](../publication.md#source-and-release-history), and
current notes are in [../releases/v0.2.2.md](../releases/v0.2.2.md).
