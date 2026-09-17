# The Raiwind Transect: exploratory results

**Status: computed, reproducible, not field-validated. Do not present this as measured present-day access.**

## Main result

The recorded BHU inventory reaches **98.74% of achievable modelled coverage** at 20 minutes.
Actual-inventory coverage is 96.52% of retained population;
the best feasible placement covers 97.75%.
Solver status: **OPTIMAL**. Observed greedy approximation gap: 0.0000%.
The denominator is 7,622,712 modelled people, not a current census count.
There are 74 internal clinic slots and 71 fixed buffer clinics.

## Interpretation

This is a same-budget relocation counterfactual, not a proposal to close clinics.
It models uncapacitated driving access, not walking, public transport, quality, opening hours or patient demand.
The five-tehsil corridor is not all of Lahore. Libraries and e-Khidmat centres are not included.
Mixed vintages (WorldPop 2020, WorldCover 2021, official inventory/OSM retrieved 2026) make this a scenario.
Only candidate-grid optimality is claimed, not continuous geographic optimality or buildability.

## Tehsil results

| tehsil | pop | n_facilities | cov_actual | cov_optimal | gap_pts |
| --- | --- | --- | --- | --- | --- |
| Kasur | 1223789.8336 | 26 | 0.9339 | 0.9566 | 2.2726 |
| Kot Radha Kishan | 677339.2712 | 14 | 0.9262 | 0.9704 | 4.4166 |
| Pattoki | 1057227.0535 | 21 | 0.9344 | 0.9575 | 2.319 |
| Model Town | 2783108.1836 | 6 | 0.9975 | 0.9975 | 0.0 |
| Raiwind | 1881247.5169 | 7 | 0.9692 | 0.9753 | 0.607 |
| ALL | 7622711.8587 | 74 | 0.9652 | 0.9775 | 1.2287 |

Each tehsil's counterfactual coverage comes from the globally selected sites, not a separate tehsil optimum.
Percentage-point gains are distinct from current coverage divided by achievable coverage.
The two cov_ columns are fractions, not percentages.

## Descriptive objective comparison

| objective | mean_dist_m | jaccard | population_weighted_jaccard | rank |
| --- | --- | --- | --- | --- |
| population | 2305.9833 | 0.9578 | 0.9874 | 3.0 |
| poorest | 1876.7166 | 0.9587 | 0.9896 | 1.0 |
| road_access | 2141.6931 | 0.9578 | 0.9874 | 2.0 |

Lower nearest-site distance and higher covered-cell Jaccard overlap rank better.
This is resemblance between selected solutions, not an explanation of historical choices.

## Sensitivity results

| case | cov_actual | cov_optimal | current_pct_lower | current_pct_upper | solver_status |
| --- | --- | --- | --- | --- | --- |
| baseline | 0.9652 | 0.9775 | 98.743 | 98.743 | OPTIMAL |
| pop_high | 0.9652 | 0.9775 | 98.743 | 98.743 | OPTIMAL |
| pop_low | 0.9652 | 0.9775 | 98.743 | 98.743 | OPTIMAL |
| slow_roads | 0.8925 | 0.9692 | 92.0797 | 92.0797 | OPTIMAL |
| threshold_15 | 0.8925 | 0.9692 | 92.0797 | 92.0797 | OPTIMAL |
| threshold_45 | 0.9769 | 0.9801 | 99.6762 | 99.6762 | OPTIMAL |
| threshold_30 | 0.9759 | 0.98 | 99.5805 | 99.5805 | OPTIMAL |
| fast_roads | 0.9748 | 0.9794 | 99.5293 | 99.5293 | OPTIMAL |
| longer_snap_connectors | 0.8925 | 0.9692 | 92.0797 | 92.0797 | OPTIMAL |

Coverage columns are fractions; current_pct columns are percentages of achievable coverage.
The 20-minute threshold is an analytical assumption, not an asserted clinical or government service standard.

## Method and literature

Let a_ij=1 if demand cell i reaches site j within the threshold. Maximise sum_i population_i*y_i,
subject to y_i <= sum_j a_ij*x_j, exactly k internal sites, and every buffer site fixed open.
Both x and y are binary. OR-Tools/SCIP solves the integer program; greedy adds maximum uncovered population at each step.
Existing internal sites are candidates, so the actual layout is feasible under the same assumptions.
The empirical greedy gap is separate from the worst-case 1-1/e guarantee for monotone coverage under a cardinality constraint
(applied to the remaining gain after fixed facilities).

- Church and ReVelle (1974), [The maximal covering location problem](https://doi.org/10.1111/j.1435-5597.1974.tb00902.x).
- Nemhauser, Wolsey and Fisher (1978), [An analysis of approximations for maximizing submodular set functions—I](https://thibaut.horel.org/submodularity/papers/nemhauser1978.pdf).
- Solver: [OR-Tools MIP](https://developers.google.com/optimization/mip/mip_example).

Directed OSM paths preserve one-way restrictions. Snap connectors use 5 km/h; snaps over 1 km are unreachable.
The routing graph is clipped to Pakistan; disconnected components are retained.
Population is aggregated to 500 m cells with centroid boundary inclusion and a five-person minimum.
These raster operations are not asserted to conserve a polygon's population exactly.
RWI is a proxy, assigned by nearest observation; ties are retained together at quantile boundaries.
Road density is a screening indicator, not proof of OSM completeness.
Objective-fit ranks are descriptive: equifinal optimal solutions and correlated objectives prevent inference of policy intent.

At this threshold the union of all candidates can cover 7,451,072 people.
Does the best solution cover that entire union? **True**.
If yes, the budget is sufficient to saturate feasible coverage and many site sets can tie;
their distance-to-actual rankings are especially weak evidence for identifying an objective.
There are 475 cells (151,889 people) with no finite candidate route,
including rejected long snaps and disconnected components. These people remain in the denominator.
The snapping rule rejects 447 demand-cell snaps and
7 recorded clinic snaps. Review these before attributing any gap to siting.

## Robustness and reproducibility

See processed/sensitivity.csv and figures/b11_sensitivity.png for 15/20/30/45-minute and speed/connector scenarios.
Uniform population scaling changes counts but not percentages; it is not spatial uncertainty analysis.
See processed/reproducibility.json for source hashes and fresh-directory analytical replay.
This replay uses frozen model inputs; it is not independent-machine or independent-data validation.
The raw-source manifest is raw/terrain_sources.json. Large public inputs are rebuilt by the downloader rather than stored in Git.

## Outstanding validity checks

349 official source records yield 145 included clinics;
3 included records touch overlapping source tehsils.
Unresolved coordinates are omitted and collocated records retained pending checks; both can affect the budget and headline.
No independent places file was supplied. OSM name/distance matches are not human verification.
No observed journey times have been supplied. Review routes and facility issues before making substantive claims.
Detailed input QA is retained in facilities.meta.json, demand.meta.json and travel_matrix.meta.json.
