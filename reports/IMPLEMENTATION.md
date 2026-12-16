# Implementation and corrections — 17 September 2026

Person B's existing B1–B7 commits were retained, not replaced or claimed as new work.
The shared 20-minute baseline remains; 30 minutes is a sensitivity case.

Completed implementation:

- Public-source cached downloads, archive extraction and provenance manifests.
- Broader official BHU inventory (neighbouring districts for the fixed buffer).
- B8 objective similarity, B9 sensitivity, B10 results table, B11 charts, B12 hash manifest and fresh-directory analytical replay.
- Shared J1 directed routing and J2 observation queue/scoring entry points.
- End-to-end runner, exploratory report, offline page and human-review checklist.
- Synthetic integration, directionality, parallel-edge and evaluation tests.

Methodological corrections to the inherited code:

- Keep equal RWI values together at tercile cutpoints; label unequal-sized ties.
- Restrict RWI and routing to Pakistan; preserve disconnected road components.
- Count physical road geometries once, not once per directed edge; use geodesic raster pixel areas.
- Treat road density as a screening indicator, not proof of mapping completeness.
- Record demand resampling/centroid exclusions rather than claiming exact mass conservation.
- Treat overlapping tehsil membership as an explicit exploratory rule, blocked in strict validation.
- Use minimum parallel-edge travel time in sparse routing, not summed travel times.
- Distinguish MIP bound gaps, empirical greedy gaps, percentage-point gains and actual/achievable ratios.

Human facility validation, observed traffic calibration, independent places validation,
an independent-machine rebuild and practical site feasibility cannot be supplied by
automated code. They remain explicitly outstanding, not ticked off as completed.
Population is 2020, land cover 2021, roads/inventory 2026: results are mixed-vintage scenarios.

No assertion about the planners' motives, causal effects or present-day patient access
follows from a descriptive objective-fit ranking.
