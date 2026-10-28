# Parity record

Tracks the exact R environment used to generate the golden fixtures under
`tests/data/golden/`. Every fixture added to that directory must have a
corresponding entry here so a parity mismatch can be traced back to a known,
reproducible R run.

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

No fixtures have been generated yet. This file is a placeholder until Phase 0
reference capture is complete.
