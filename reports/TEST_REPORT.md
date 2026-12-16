# Verification — 17 September 2026

- `python -m pytest -q`: **28 passed**. Only dependency deprecation warnings.
- Real public-data workflow: terrain preparation, 5,624-cell demand grid,
  1,641 candidates, directed network matrices, exact and greedy solutions,
  three objectives, nine sensitivity scenarios, tables and maps executed.
- Baseline and all nine sensitivity scenarios: **OPTIMAL** solver status.
- Fresh temporary-directory analytical replay: **passed**. See
  `processed/reproducibility.json` for environment, hashes and replay evidence.
- The baseline optimum covers the union of all 20-minute candidate catchments;
  the greedy solution has a zero empirical gap. This is not a general guarantee
  that greedy always attains an optimum.
- Human facility verification: **not done** (zero accepted human records).
- Independent places validation: **not done** (dataset not supplied).
- Empirical journey-time validation: **not done** (queue prepared, not observations).
- Independent-machine full raw-data rebuild: **not claimed**.

Tests cover brute-force comparisons on small MCLP instances, fixed facilities,
directed routes, parallel-edge minimum weights, stale-input detection, data
contracts, geocoding ambiguity, objective overlap, sensitivity invariants,
charts, and a fresh-directory analytical replay.
