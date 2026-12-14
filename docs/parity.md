# Parity record

Tracks the exact R environment used to generate the golden fixtures under
`tests/data/golden/`. Every fixture added to that directory must have a
corresponding entry here so a parity mismatch can be traced back to a known,
reproducible R run.

## Check or reproduce the fixtures in Python

Run from the repository root.

```sh
python tools/generate_golden_fixtures.py
python tools/generate_golden_fixtures.py --output-dir /tmp/pyxxdi-fixtures
```

The [Python generator](../tools/generate_golden_fixtures.py) uses only the
standard library. It reads the checked-in `wosdata.csv` and calculates all 12
expected results independently of `pyxxdi`. By default it compares their values
and ordered labels against the original R JSON files. With `--output-dir`, it
writes regenerated JSON and a copy of the input CSV to an empty directory.

## R fixture provenance

Fill in one entry per fixture batch, in the format below, when fixtures are
generated.

## Template

```
### <fixture batch name or date>

- R version:
- xxdi package version (CRAN):
- agop version (if used):
- Platform:
- Generating script / commands:
- Notes:
```

### 2026-11-25 — Phase 0 initial fixtures

- R version: R version 4.5.2 (2025-10-31)
- xxdi package version (CRAN): 1.26.8
- agop version: 0.2.4 (installed as an xxdi Import; not used directly by the R script)
- Other xxdi Imports used: checkmate 2.3.4, dplyr 1.2.1, ggplot2 4.0.3, tidyr 1.3.2
- jsonlite version (fixture export only, not an xxdi dependency): 2.0.0
- Platform: Linux 6.18.33.2-microsoft-standard-WSL2 (x86_64-pc-linux-gnu)
- Generating script: [original R generator](https://github.com/abhirupnandy/pyxxdi/blob/177d732/tools/r/generate_golden_fixtures.R),
  run as `Rscript tools/r/generate_golden_fixtures.R` from the repo root.
- Input data: the bundled `WoSdata` dataset (2355 rows), exported verbatim as
  `tests/data/golden/wosdata.csv`. Columns: `UT.Unique.WOS.ID` (id), `Times.Cited.WoS.Core`
  (cit), `Keywords.Plus` (kw, `;`-delimited), `WoS.Categories` (cat, `;`-delimited).
- Fixture contents, one JSON file per function/type combination:
  - `h_index.json`, `g_index.json`: `{"value": <int>}`.
  - `x_index_{h,g}.json`: `{"value": <int>, "keywords": [...]}`.
  - `xc_index_{h,g}.json`: `{"value": <int>, "keywords": [...]}` (keyword strings include
    `"KEYWORD (Category)"` pairing, as returned by R).
  - `xd_index_{h,g}.json`: `{"value": <int>, "categories": [...]}`, `variant = "U"` only —
    the `"f"` and `"FN"` variants need an `inst_count`/`mfc` input WoSdata doesn't have, and
    are deferred to whichever phase implements `xd_index` variants.
  - `xo_index_{h,g}.json`: `{"value": <int>, "categories": [...]}`.
  - `ivw_xd_index_{h,g}.json`: `{"value": <int>, "categories": [...]}`, generated with
    `vfc = NULL` (R estimates sample variances from the data itself). R printed messages
    during generation: 26 categories were excluded for missing/inestimable variance, and 1
    category ("Limnology") had zero variance and was assigned a 0.01 floor. The Python port
    must reproduce this exact fallback behaviour, not silently drop or re-derive it
    differently — see `ivw_xd_index`'s Phase 3 formula check.
- Notes: `h_index`/`g_index` do not take a `type` argument (only `x_index`/`xc_index`/
  `xd_index`/`xo_index`/`ivw_xd_index` do); fixtures above reflect that.
