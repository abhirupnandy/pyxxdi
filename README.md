# pyxxdi

`pyxxdi` is a Python port of the R package [xxdi](https://CRAN.R-project.org/package=xxdi)
for assessing institutional research expertise with Web of Science data. The
x-index identifies core research themes from publication keywords. The xd-index
measures how broadly an institution's research strengths extend across subject
categories. The package also provides the standard h- and g-indices for
publication citations.

See the [Python package manual](docs/manual.md) for function signatures,
parameters, and worked examples.

## Installation

Install from the repository with Python 3.10 or later. The Python package uses
pandas and NumPy and runs independently of R.

```sh
git clone https://github.com/abhirupnandy/pyxxdi.git
cd pyxxdi
python -m pip install .
```

## Example

Run this from the repository root. The example uses the R package's
[`WoSdata` dataset](https://cran.csiro.au/web/packages/xxdi/refman/xxdi.html#WoSdata),
exported as [CSV](tests/data/golden/wosdata.csv). It contains 2,355 publications
from one institution.

```python
import pandas as pd

from pyxxdi import g_index, h_index, ivw_xd_index, x_index, xd_index

papers = pd.read_csv("tests/data/golden/wosdata.csv")
cit = "Times.Cited.WoS.Core"
id_col = "UT.Unique.WOS.ID"
kw = "Keywords.Plus"
cat = "WoS.Categories"

print(h_index(papers, cit=cit))  # 77
print(g_index(papers, cit=cit))  # 105

x = x_index(papers, kw=kw, id=id_col, cit=cit)
xd = xd_index(papers, cat=cat, id=id_col, cit=cit)
ivw = ivw_xd_index(papers, cat=cat, id=id_col, cit=cit)

print(x["value"], xd["value"], ivw["value"])  # 254 81 9
print(x["keywords"][:3])  # ['NANOPARTICLES', 'IN-VITRO', 'BIOSYNTHESIS']
```

For your own data, pass a pandas DataFrame with one row per publication.
`cit` names the citation count column. The expertise indices also require
`id` for publication identifiers and `kw` or `cat` for keywords or subject
categories. When a cell contains several keywords or categories, `dlm` controls
how they are split. The default is a semicolon.

## Available indices

| Function | What it measures | Result |
| --- | --- | --- |
| `h_index` | Hirsch's h-index from publication citation counts | Integer |
| `g_index` | Egghe's g-index from publication citation counts | Integer |
| `x_index` | Expertise across themes defined by keywords | Dictionary with `value` and `keywords` |
| `xd_index` | Breadth of expertise across subject categories | Dictionary with `value` and `categories` |
| `ivw_xd_index` | Breadth of expertise with citation totals weighted by inverse category variance | Dictionary with `value` and `categories` |

The expertise indices take `type="h"` (default) or `type="g"`. With h-type
ranking, the top *k* keywords or categories each need a score of at least *k*.
With g-type ranking, the top *k* need a combined score of at least *k²*.
The index is the largest *k* that meets the rule.
The returned keywords or categories are ordered by score.

Both `x_index` and `xd_index` support three variants with either rank rule:

- `variant="U"` (default) sums whole citation counts by keyword or category.
- `variant="f"` divides each publication's citations by its institution count.
  Pass the count column name as `inst`.
- `variant="FN"` divides citations by the keyword or category mean. Pass
  `mfc` with a `mean` column and a `kw` column for `x_index` or a `cat`
  column for `xd_index` to use population means. The default uses sample means.

The Python `x_index` variants `"f"` and `"FN"` adapt the R xd-index adjustments
to keyword scores.

`ivw_xd_index` uses sample variances by default. To supply population variances,
pass `vfc` with `cat` and `var` columns. Categories without a variance are
excluded, and zero variances are replaced with `0.01`.

The Python port targets `xxdi` 1.26.8. Expected R results and their provenance
are recorded in the [parity notes](docs/parity.md). The [roadmap](docs/ROADMAP.md)
covers the remaining indices (`xc_index` and `xo_index`) and plotting support.

## References

- Lathabai, H. H., Nandy, A., and Singh, V. K. (2021). [x-index: Identifying
  core competency and thematic research strengths of institutions using an NLP
  and network based ranking framework](https://doi.org/10.1007/s11192-021-04188-3).
- Nandy, A., Lathabai, H. H., and Singh, V. K. (2023). [x_d-index: An overall
  scholarly expertise index for the research portfolio management of
  institutions](https://doi.org/10.5281/zenodo.8305585).
- [R package reference manual](https://cran.csiro.au/web/packages/xxdi/refman/xxdi.html)
  and [citation information](https://cran.csiro.au/web/packages/xxdi/citation.html).

Licensed under [GPL-3.0](LICENSE).
