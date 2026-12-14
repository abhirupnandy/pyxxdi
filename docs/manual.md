# pyxxdi package manual

`pyxxdi` measures publication impact and institutional research expertise from
Web of Science exports or similarly structured bibliometric data. This manual
covers the Python API in development. The reference implementation is
[`xxdi` 1.26.8 for R](https://cran.csiro.au/web/packages/xxdi/refman/xxdi.html).

## Contents

- [Installation and input data](#installation-and-input-data)
- [Ranking and results](#ranking-and-results)
- [`h_index`](#h_index) and [`g_index`](#g_index)
- [`x_index`](#x_index)
- [`xd_index`](#xd_index)
- [`ivw_xd_index`](#ivw_xd_index)
- [Web of Science example data](#web-of-science-example-data)
- [References](#references)

## Installation and input data

Use Python 3.10 or later. From a local clone of the repository, run
`python -m pip install .`. The Python package uses pandas and NumPy.
See the [README](../README.md#installation) for the clone command.

Pass a pandas DataFrame with one row per publication. The function arguments
name columns in that frame, so your column names can differ from the original
export. Pass the publications of the institution or group you want to assess.
Rows are counted as supplied, including any duplicate records.

| Argument | Column contents |
| --- | --- |
| `cit` | A non-negative integer citation count per publication. Numeric strings and decimal values are coerced to integers, with decimals truncated toward zero. Missing or unparseable counts are dropped. |
| `id` | A publication identifier. Required by the expertise indices, which drop rows with missing identifiers. For `h_index` and `g_index`, this column is optional and must have complete values when supplied. |
| `kw` | Indexed keywords, such as Keywords Plus. Required by `x_index`. |
| `cat` | Subject categories, such as Web of Science Categories. Required by `xd_index` and `ivw_xd_index`. |

The input must have at least two rows before filtering. The citation indices
require at least one column and the expertise indices require at least three.
Missing keyword or category cells are dropped. When a cell contains several
labels, use the same delimiter throughout that column. The `dlm` argument is
a regular expression and defaults to `";"`. For a literal pipe, use
`dlm=r"\|"`. Category indices discard blank labels after trimming, while
`x_index` discards empty fields before trimming. Use a missing value or an
empty string to represent a publication with no keywords.

A missing required column raises `KeyError`. Too few rows or columns,
negative citation counts after coercion, or data with no usable values raise
`ValueError`. Use the default `plot=False` in this version. Plotting is
scheduled in the [roadmap](ROADMAP.md), along with `xc_index` and `xo_index`.

The examples below use this small dataset. Run the setup first.

```python
import pandas as pd

from pyxxdi import g_index, h_index, ivw_xd_index, x_index, xd_index

papers = pd.DataFrame(
    {
        "paper_id": ["P1", "P2", "P3", "P4"],
        "citations": [8, 4, 2, 0],
        "keywords": ["fibres;coatings", "fibres", "batteries", "coatings"],
        "categories": ["Materials;Energy", "Materials", "Energy", "Chemistry"],
        "institutions": [2, 1, 2, 1],
    }
)
```

## Ranking and results

The citation indices rank individual papers by citation count. The expertise
indices first sum citation scores by keyword or subject category and rank
those totals. A publication with several labels contributes its score to each
label. For example, the eight citations to `P1` count toward both Materials
and Energy under the unconditional xd-index.

- The h-type index is the largest rank *k* for which the score at rank *k* is
  at least *k*.
- The g-type index is the largest rank *k* for which the top *k* scores sum
  to at least *k²*.

`h_index` and `g_index` return an integer. The three expertise functions
return a dictionary with the integer `value` and the top `value` labels in
descending score order. Tied scores follow the ascending order of the labels.
A zero index yields an empty list of core labels.

## `h_index`

`h_index(df, cit, id=None, plot=False)`

Calculate Hirsch's h-index for a set of publications. The optional `id`
argument validates the identifier column when provided. In the example, two
papers have at least two citations each. The third most cited paper has two
citations, so the h-index is 2.

```python
print(h_index(papers, cit="citations"))  # 2
```

## `g_index`

`g_index(df, cit, id=None, plot=False)`

Calculate Egghe's g-index for a set of publications. The top three papers in
the example have 14 citations in total, enough to meet the threshold of 9.
The top four also have 14 citations, below the threshold of 16.

```python
print(g_index(papers, cit="citations"))  # 3
```

## `x_index`

`x_index(df, kw, id, cit, type="h", dlm=";", plot=False, *, inst=None, mfc=None, variant="U")`

Identify core research themes from keyword citation totals. The result
contains `value` and `keywords`. Each citation variant works with
`type="h"` (default) or `type="g"`.

| Variant | Citation score assigned to each keyword of a publication |
| --- | --- |
| `"U"` | Full citation count. This is the default and matches the R x-index. |
| `"f"` | Citation count divided by the number of institutions on the publication. Pass the count column as `inst`. Counts must be at least 1 after integer coercion, and missing counts are dropped. |
| `"FN"` | Citation count divided by the mean for that keyword. The default uses the sample mean. |

For population means in the field-normalised calculation, pass `mfc` with
string keyword names in `kw` and non-negative numeric values in `mean`.
The table must contain complete values. Keywords absent from it are excluded,
and zero means are replaced with `0.01`. The fractional and field-normalised
x-index variants adapt the R xd-index adjustments to keyword totals.

```python
result = x_index(papers, "keywords", "paper_id", "citations", type="g")
print(result)  # {'value': 3, 'keywords': ['fibres', 'coatings', 'batteries']}

fractional = x_index(
    papers, "keywords", "paper_id", "citations", inst="institutions", variant="f"
)
print(fractional)  # {'value': 2, 'keywords': ['fibres', 'coatings']}

keyword_means = pd.DataFrame({"kw": ["fibres", "coatings"], "mean": [6.0, 4.0]})
normalised = x_index(
    papers, "keywords", "paper_id", "citations", mfc=keyword_means, variant="FN"
)
print(normalised)  # {'value': 2, 'keywords': ['coatings', 'fibres']}
```

## `xd_index`

`xd_index(df, cat, id, cit, inst=None, mfc=None, type="h", dlm=";", variant="U", plot=False)`

Assess institutional expertise across subject categories. The result contains
`value` and `categories`. Choose the citation score with `variant` and use
`type="h"` (default) or `type="g"` with any variant.

| Variant | Citation score assigned to each category of a publication |
| --- | --- |
| `"U"` | Full citation count. This is the default. |
| `"f"` | Citation count divided by the number of institutions on the publication. Pass the count column as `inst`. Counts are coerced to integers and must be at least 1 when present. Publications with missing counts are dropped. |
| `"FN"` | Citation count divided by the category mean. By default, the mean is estimated from the supplied publications for each category. Pass `mfc` to use population means. |

`mfc` is a DataFrame with string category names in `cat` and non-negative
numeric values in `mean`. The table must contain complete values. In the
field-normalised calculation, categories with no entry in `mfc` are excluded
and zero means are replaced with `0.01`.

```python
result = xd_index(papers, "categories", "paper_id", "citations", type="g")
print(result)  # {'value': 3, 'categories': ['Materials', 'Energy', 'Chemistry']}

fractional = xd_index(
    papers, "categories", "paper_id", "citations",
    inst="institutions", variant="f",
)
print(fractional)  # {'value': 2, 'categories': ['Materials', 'Energy']}

means = pd.DataFrame({"cat": ["Materials", "Energy"], "mean": [6.0, 5.0]})
normalised = xd_index(
    papers, "categories", "paper_id", "citations", mfc=means, variant="FN"
)
print(normalised)  # {'value': 2, 'categories': ['Energy', 'Materials']}
```

## `ivw_xd_index`

`ivw_xd_index(df, cat, id, cit, vfc=None, type="h", dlm=";", plot=False)`

Divide each publication's citation count by the variance for its category.
Sum these adjusted scores for each category, then apply the h- or g-type rule.
The result contains `value` and `categories`.

By default, the function estimates the sample variance within each category
using the sample size minus one as the divisor. A category with only one
usable observation has no sample variance and is excluded. To use population
variances, pass `vfc` with string category names in `cat` and non-negative
numeric values in `var`. The table must contain complete values. Categories
absent from the table are excluded, and zero variances are replaced with
`0.01`. The function reports these exclusions and replacements through
Python's logging system at the `INFO` level.

```python
sample = ivw_xd_index(papers, "categories", "paper_id", "citations")
print(sample)  # {'value': 1, 'categories': ['Materials']}

variances = pd.DataFrame({"cat": ["Materials", "Energy"], "var": [8.0, 2.0]})
population = ivw_xd_index(
    papers, "categories", "paper_id", "citations", vfc=variances, type="g"
)
print(population)  # {'value': 2, 'categories': ['Energy', 'Materials']}
```

## Web of Science example data

The repository includes a [CSV export of `WoSdata`](../tests/data/golden/wosdata.csv)
from the R package. It contains 2,355 publications from one institution from
2011 through 2020. Use the following column names with the example in the
[README](../README.md#example). The [parity record](parity.md) documents the
R version and the reference results used in testing.

| Argument | CSV column |
| --- | --- |
| `id` | `UT.Unique.WOS.ID` |
| `cit` | `Times.Cited.WoS.Core` |
| `kw` | `Keywords.Plus` |
| `cat` | `WoS.Categories` |

## References

- Lathabai, H. H., Nandy, A., and Singh, V. K. (2021). [x-index and thematic
  research strengths](https://doi.org/10.1007/s11192-021-04188-3).
- Nandy, A., Lathabai, H. H., and Singh, V. K. (2023). [xd-index and
  institutional expertise diversity](https://doi.org/10.5281/zenodo.8305585).
- [R package citation and authorship](https://cran.csiro.au/web/packages/xxdi/citation.html).

`pyxxdi` is distributed under the [GPL-3.0 license](../LICENSE).
