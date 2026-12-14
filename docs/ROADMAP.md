# Roadmap — pyxxdi

Phased plan for porting the R package `xxdi` (CRAN, v1.26.x) to Python. Each phase is
developed on its own branch (`phase-N-<slug>`) and merged to `main` when complete. A
version tag (`vX.Y.Z`) is created only at the end of a phase, per the plan below.

## Phase 0 — Setup and reference

- Project scaffold: `pyproject.toml` (src layout, GPL-3.0), ruff/black config, pre-commit,
  pytest skeleton.
- Capture the R reference manual and golden fixtures under `tests/data/golden/`.
- Record the R and package version used to generate fixtures in `docs/parity.md`.
- Resolve open questions in `CLAUDE.md` that block later phases.

## Phase 1 — Core citation indices

- `h_index`, `g_index`: direct ports, no bibliometric-category dependency.
- Reimplement `agop::index.h`/`agop::index.g` as private `_index_h`/`_index_g` numpy
  helpers (no `agop` runtime dependency — see CLAUDE.md Code standards).
- Parity tests against golden fixtures, including ties and zero-citation edge cases.

## Phase 2 — x-index and xd-index

- `x_index`, `xd_index`, each with a `type = "h" | "g"` argument (there is no separate
  "x_g"/"x_dg" function — `type` swaps the `_index_h`/`_index_g` helper from Phase 1).
- Handling of multi-value delimiter fields (`;`, `/`, `:`, `,`) via `dlm`.
- Edge-case tests: empty keyword/category cells, NA in `cit`.

## Phase 3 — IVW-adjusted xd-index

- `ivw_xd_index` (also takes `type`).
- Use the category ranking from Nandy, Lathabai & Singh (2023) with the
  inverse-variance adjustment from `ivw_xd_index` in xxdi 1.26.8.

## Phase 4 — xc-index and xo-index

- `xc_index` (category-adjusted expertise index) and `xo_index` (overall expertise index,
  combining keywords and categories), each with `type`.
- Not in the original CLAUDE.md function list; added after checking the xxdi 1.26.8 source,
  where both are exported alongside x_index/xd_index/ivw_xd_index.

## Phase 5 — Plotting support

- Optional `plot` extra (matplotlib). `plot=False` remains the default everywhere and the
  core package must not import matplotlib.

## Phase 6 — Packaging and docs

- Finalize public API surface (`__all__`), NumPy-style docstrings citing source papers.
- Usage documentation and examples using the bundled `WoSdata`-equivalent dataset.

## Phase 7 — v1.0.0 release

- Full parity test suite green against golden fixtures.
- `CHANGELOG.md` finalized, `vX.Y.Z` tag cut.

## Resolved questions

See "Resolved questions" in `CLAUDE.md` for the full detail (x_g/x_dg naming, `agop`,
minimum Python version 3.10, licence confirmation).
