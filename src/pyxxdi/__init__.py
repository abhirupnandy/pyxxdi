"""pyxxdi: Python port of the R package xxdi.

Institutional expertise indices computed from Web of Science bibliometric
exports: h-, g-, x-, xd-, and IVW-adjusted xd-index.
"""

from ._citation import g_index, h_index
from ._expertise import ivw_xd_index, x_index, xd_index

__version__ = "0.1.0.dev0"

__all__ = ["g_index", "h_index", "ivw_xd_index", "x_index", "xd_index"]
