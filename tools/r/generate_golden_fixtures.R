#!/usr/bin/env Rscript
# Generates golden fixtures for pyxxdi from the R xxdi package's bundled WoSdata.
# Run from the repo root once per fixture refresh; output goes to tests/data/golden/.
# Requires: xxdi, jsonlite (both from CRAN). Record the package versions used in
# docs/parity.md alongside the fixture batch this produces.

library(xxdi)
library(jsonlite)

out_dir <- "tests/data/golden"
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

data(WoSdata)
write.csv(WoSdata, file.path(out_dir, "wosdata.csv"), row.names = FALSE, na = "")

write_json_result <- function(name, result) {
  jsonlite::write_json(result, file.path(out_dir, paste0(name, ".json")),
                        auto_unbox = TRUE, pretty = TRUE)
}

id_col <- "UT.Unique.WOS.ID"
cit_col <- "Times.Cited.WoS.Core"
kw_col <- "Keywords.Plus"
cat_col <- "WoS.Categories"

write_json_result("h_index", list(value = h_index(
  df = WoSdata, id = id_col, cit = cit_col, plot = FALSE
)))

write_json_result("g_index", list(value = g_index(
  df = WoSdata, id = id_col, cit = cit_col, plot = FALSE
)))

for (t in c("h", "g")) {
  r <- x_index(df = WoSdata, kw = kw_col, id = id_col, cit = cit_col, type = t, plot = FALSE)
  write_json_result(paste0("x_index_", t), list(value = r$x.index, keywords = r$x.keywords))

  r <- xc_index(df = WoSdata, kw = kw_col, cat = cat_col, id = id_col, cit = cit_col, type = t, plot = FALSE)
  write_json_result(paste0("xc_index_", t), list(value = r$xc.index, keywords = r$xc.keywords))

  r <- xd_index(df = WoSdata, cat = cat_col, id = id_col, cit = cit_col, type = t, variant = "U", plot = FALSE)
  write_json_result(paste0("xd_index_", t), list(value = r$xd.index, categories = r$xd.categories))

  r <- xo_index(df = WoSdata, kw = kw_col, cat = cat_col, id = id_col, cit = cit_col, type = t, plot = FALSE)
  write_json_result(paste0("xo_index_", t), list(value = r$xo.index, categories = r$xo.keywords))

  r <- ivw_xd_index(df = WoSdata, cat = cat_col, id = id_col, cit = cit_col, type = t, plot = FALSE)
  write_json_result(paste0("ivw_xd_index_", t), list(value = r$ivw.xd.index, categories = r$ivw.xd.categories))
}

cat("Golden fixtures written to", out_dir, "\n")
