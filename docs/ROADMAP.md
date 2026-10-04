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
- Parity tests against golden fixtures, including ties and zero-citation edge cases.

## Phase 2 — x-index and xd-index

- `x_index`, `xd_index`.
- Handling of multi-value delimiter fields (`;`, `/`, `:`, `,`) via `dlm`.
- Edge-case tests: empty keyword/category cells, NA in `cit`.

## Phase 3 — IVW-adjusted xd-index

- `ivw_xd_index`.
- Confirm inverse-variance weighting formula against Lathabai, Nandy & Singh (2021).

## Phase 4 — x_g and x_dg variants

- Blocked on open question 1 (exact definitions, and whether 2021/2023/2024 papers differ).
- Implement once definitions are confirmed.

## Phase 5 — Plotting support

- Optional `plot` extra (matplotlib). `plot=False` remains the default everywhere and the
  core package must not import matplotlib.

## Phase 6 — Packaging and docs

- Finalize public API surface (`__all__`), NumPy-style docstrings citing source papers.
- Usage documentation and examples using the bundled `WoSdata`-equivalent dataset.

## Phase 7 — v1.0.0 release

- Full parity test suite green against golden fixtures.
- `CHANGELOG.md` finalized, `vX.Y.Z` tag cut.

## Open questions blocking later phases

See "Open questions" in `CLAUDE.md`. Do not implement anything tied to these until answered:

1. Exact definitions of x_g and x_dg, and whether the 2021, 2023, and 2024 papers differ.
2. Whether `agop` (R dependency) is needed in the Python port, and which functions it supports.
3. Minimum Python version.
4. Licence confirmation against the R package.
