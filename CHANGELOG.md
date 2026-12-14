# Changelog

All notable changes to this project are documented here. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## Unreleased

### Added

- Fractional and field-normalised variants of `x_index`, available with
  both h- and g-type ranking.
- `ivw_xd_index` with h- and g-type ranking based on sample or supplied
  category citation variances.
- `xd_index` with h- and g-type ranking of subject categories and support for
  unconditional, fractional, and field-normalised citation totals.
- `x_index` with h- and g-type ranking, custom delimiters, and core keywords.
- `h_index` and `g_index`, ported from xxdi (R)'s `h_index`/`g_index`. Citation ranking
  itself is handled by private `_index_h`/`_index_g` helpers (numpy reimplementations of
  `agop::index.h`/`agop::index.g`, so the Python port doesn't need an R-interop dependency).
