# Repository Guidelines

## Project Structure

`pyxxdi` is a Python port of the R package `xxdi` for bibliometric indices.
The public API lives in `src/pyxxdi/__init__.py`. Citation and expertise
calculations live in `_citation.py` and `_expertise.py`. Reuse `_agop.py` for
h- and g-type ranking and `_validate.py` for input checks. Tests are in
`tests/`, with reference data in `tests/data/golden/`. See `docs/manual.md`
for usage, `docs/ROADMAP.md` for scope, and `docs/parity.md` for fixture provenance.

## Build and Development

Use Python 3.10 or later and run these commands from the repository root.

- `python -m pip install -e ".[dev]"` installs the package in editable mode with development tools.
- `python -m pytest` runs the test suite.
- `ruff check .` checks lint and imports. `black --check .` checks formatting.
- `pre-commit run --all-files` runs the configured hooks.
- `python -m pip wheel --no-deps . -w dist` builds the distribution wheel.

## Coding Style

Use four-space indentation and Black's 88-character line length. Use
`snake_case` for functions and a leading underscore for private helpers.
Add type hints and NumPy-style docstrings to public functions, and export
them through `__all__`. Prefer vectorised pandas and NumPy operations.
Use `type="h"` or `type="g"` on the same expertise function. Preserve R
argument names and defaults for ported features. Keep matplotlib optional and
avoid importing it when `plot=False`.

## Testing

Put pytest tests in `tests/test_*.py`. For ported functions, compare both
the index value and the order of core labels against the R fixtures where
applicable. Cover missing data, ties, and delimiter handling when affected.
Check the R fixtures with `python tools/generate_golden_fixtures.py`. Use
`--output-dir` to regenerate them in an empty directory. See
`docs/parity.md` for the reference environment. Never edit a fixture to
make a failing test pass.

## Commits and Pull Requests

Work on a topic or phase branch such as `phase-4-xc-xo`. Keep commits focused
and use imperative Conventional Commit subjects such as
`feat: add keyword expertise index` or `docs: add Python package manual`.
Update the Unreleased section of `CHANGELOG.md` for features and fixes.
In pull requests, explain the behavior change, list verification commands,
and link the relevant issue or R reference when available.
