# Verification record — 17 September 2026

Publication revision retested on 18 September 2026: **38 passed**, with 28
dependency deprecation warnings. The report generator now executes the
publication bookkeeping audit; the full frozen-input replay also passes.

Command: `python -m pytest -q`, from the nested TBBP project directory.

**38 tests passed**, with 26 dependency deprecation warnings and no failures.
The suite includes the original project tests, five segment-routing tests,
four optimisation tests, and an end-to-end expansion/report/replay test.

The routing tests exercise directed partial edges, parallel/reverse arcs,
off-network connectors, snap rejection, intersections, duplicates, and
topologically disconnected roads. Robust optimisation is checked against
exhaustive enumeration on a small instance, including nominal-optimal ties.

The real-data command `python -m src.expansion.run --replay` also completed.
See `verification.json`: all 75 plan sets and 675 scenario scores are checked,
including budget/site identities, robust certificates, and monotonicity in
speed and service threshold. A fresh temporary-directory replay reproduces
the three exact speed-specific optima and minimax objective for three new
clinics and a 20-minute target.

This establishes internal computational consistency, not correctness of the
real-world inventory, observed travel times, land feasibility, or an
independent-machine replication. The figures have been visually inspected.
