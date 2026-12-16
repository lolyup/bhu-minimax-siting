# Where should the next BHUs go?

## Reliable expansion planning for the Lahore–Kasur corridor

**Version 2 — completed computational case study; exploratory, not field-validated.**

## Abstract

We hold 145 recorded BHUs fixed and optimise additions of one, three or five facilities across five tehsils.
Three service targets (15, 20 and 30 minutes) and three road-speed multipliers (0.75, 1 and 1.25) create 27 budget–scenario combinations.
We compare greedy expansion, scenario-specific integer optima and minimax-regret expansion. We additionally find the most robust plan among nominally optimal ties, so arbitrary solver tie-breaking is not mistaken for an unavoidable trade-off.
All scenario, robust and tie-break runs reported solver status OPTIMAL: **True**, subject to solver tolerances, not a claim of literal zero bound gaps.
The study evaluates 75 plans in nine travel scenarios (675 cross-evaluations).

At the 20-minute target with three additions, the best nominal-optimal tie has a worst-case shortfall of 42,042 additional people against the speed-specific optima.
The unconstrained minimax plan reduces this to 10,891, a reduction of 31,150, while giving up 8,192 additional people under baseline speeds.
These are modelled coverage differences, not observed patients, avoided illness or predicted utilisation.
The regret reduction is 74.1%, while the baseline sacrifice is 42.5% of achievable expansion gain. The robust plan is preferred only under the stated absolute worst-regret criterion.

## 1. Scope and inputs

Model Town, Raiwind, Kot Radha Kishan, Pattoki and Kasur; BHUs only, not all Lahore healthcare.
The retained demand is 7,622,712 people in 5,624 500 m cells, from WorldPop 2020.
Candidate built-up locations use WorldCover 2021. Roads and the official facility inventory were retrieved in 2026.
There are 1486 eligible new grid candidates after the 1 km segment-attachment screen.
All existing facilities, including external-buffer clinics, remain fixed. No closures or relocations are proposed.
Poorest-group outcomes use nearest-point relative wealth, not measured household poverty or transport ownership.
The group is defined by the lowest local retained-cell RWI tercile, not national or population-weighted thirds. Equal values stay together. It contains 1,888 cells and 806,439 people (10.58% of retained population). The frozen inputs contain 0 missing group assignments; no population is dropped for missing group labels. The original nearest-point assignment has no documented missing-RWI imputation rule; future inputs require a fresh missing-value check.
The budgets are independent alternatives, not a nested phased rollout.

## 2. Corrected routing and version change

The previous version attached points to simplified road nodes. Version 2 projects onto the nearest eligible physical road segment and introduces partial-edge attachment nodes.
Identical reverse and parallel road geometries with the same graph endpoints are split together; original directions and costs are retained.
Road time scales with speed; straight off-network connectors remain at 5 km/h. Attachments over 1 km are unreachable, not zero-time.
The method excludes self-loops from attachment eligibility, uses one closest physical segment, and resolves exact ties by stable order. It does not verify entrances or whether a straight connector crosses a canal, railway, wall or restricted land.
Partial edge costs are proportional to projected geometric length; within-edge speeds are assumed uniform.

At baseline speeds and 20 minutes, existing recorded facilities cover **98.34%** of retained population under version 2.
Rejected demand attachments: **185**. Population with no finite route to an actual clinic: **88,912**.
The no-finite-route count INCLUDES 52,641 people with rejected attachments. The mutually exclusive remaining categories are 36,270 attached people without a finite route and 37,250 people with a finite route exceeding 20 minutes. These are model classifications, not confirmed causes of isolation.
The 1,629 attached-site total comprises 143 attached existing sites plus 1,486 eligible new sites. Two of the 145 existing records fail the 1 km attachment rule and remain fixed with no modelled coverage; this is NOT a coordinate deduplication. Their IDs are in publication_audit.json.
See baseline_version_comparison.json for the comparison to version 1. A changed estimate is not a real improvement in healthcare.
The older 98.74% actual/achievable ratio concerns a relocation model with different routing and must not be substituted for this expansion study's findings.

## 3. Experimental design and mathematical objective

Factors: additional sites k in {1,3,5}; target T in {15,20,30} minutes; road-speed multiplier s in {0.75,1,1.25}.
Travel time t_ij(s) = road_seconds_ij / (60*s) + connector_minutes_ij.
Thresholds are policy choices, not random states. Speeds are sensitivity assumptions, not empirically estimated distributions. No probabilities are assigned to scenarios.
Identical coverage scenario pairs found: 0; see scenario_design.json.

For each scenario q, subtract population already covered by the fixed inventory. Let a_ijq indicate candidate coverage and w_iq be the remaining population weight.
Choose exactly k new sites x_j, with y_iq <= sum_j a_ijq*x_j. The scenario optimum G*_q maximises sum_i w_iq*y_iq.
Greedy repeatedly selects the greatest additional uncovered population. Its observed gain gap is evaluated against G*_q.
The robust model minimises z subject to z >= G*_q - sum_i w_iq*y_iq for each selected scenario and the same cardinality/coverage constraints.
Primary robust plans use three speeds at ONE fixed target. Secondary joint-stress plans use all nine target/speed combinations and are labelled separately.
Absolute regret is measured in additional modelled people, not money. This criterion can prioritise difficult scenarios with large potential gains; it is not the only defensible risk preference.

For the tie-aware comparator, additionally require baseline-speed gain to remain at its certified optimum. Minimise worst speed regret within that nominal-optimal set.
Different coordinates are not evidence of worse performance; cross-evaluation and this tie-aware comparator distinguish interchangeable sites from actual trade-offs.

## 4. Reference results: 20 minutes, baseline speeds

| budget | actual_covered_pop | optimal_gain | greedy_gain | greedy_gap_pct |
| --- | --- | --- | --- | --- |
| 1 | 7496549.777 | 7571.9 | 7571.9 | 0.0 |
| 3 | 7496549.777 | 19266.583 | 19266.583 | 0.0 |
| 5 | 7496549.777 | 26839.43 | 26839.43 | 0.0 |

All gains are additional people beyond the fixed inventory. Greedy gaps are percentages of achievable additional gain, not total population.
Across all 27 cases, the largest observed greedy gap is 0.109%; greedy matches the optimum in 26 cases. This is an empirical comparison on these inputs, not a new approximation guarantee.
The nine one-site cases are necessarily exact for exhaustive marginal-gain greedy. The informative multi-site comparison is 17 matches out of 18.
At 15 minutes and speed x0.75, one site adds 991,982 modelled people across 241 cells, all in Model Town in the real-data run. This is a hard-threshold geographic result with unlimited facility capacity, NOT a claim that one BHU can serve that many people.

## 5. Primary robustness results at 20 minutes

| budget | best_nominal_tiebreak_worst_regret | robust_worst_regret | reference_cost_of_robustness |
| --- | --- | --- | --- |
| 1 | 30478.533 | 7571.9 | 7571.9 |
| 3 | 42041.772 | 10891.436 | 8191.991 |
| 5 | 38929.53 | 8217.138 | 8217.138 |

The cost of robustness is lost baseline-speed coverage relative to the nominal optimum; it is not a construction cost.
For one addition, inspect whether the robust site's baseline gain is zero: a minimax recommendation may prioritise protection against slower travel over immediate baseline gains. It should not be adopted without agreeing the decision criterion.

## 6. All fixed-target speed comparisons

| budget | threshold_min | reference_worst_regret | best_nominal_tiebreak_worst_regret | robust_worst_regret | reference_cost_of_robustness |
| --- | --- | --- | --- | --- | --- |
| 1 | 15 | 73115.459 | 7358.055 | 7358.055 | 0.0 |
| 1 | 20 | 30478.533 | 30478.533 | 7571.9 | 7571.9 |
| 1 | 30 | 450.94 | 450.94 | 450.94 | 0.0 |
| 3 | 15 | 84099.284 | 10983.825 | 10983.825 | 0.0 |
| 3 | 20 | 42124.993 | 42041.772 | 10891.436 | 8191.991 |
| 3 | 30 | 3544.135 | 3544.135 | 3544.135 | 0.0 |
| 5 | 15 | 104140.543 | 31025.084 | 14018.415 | 14018.415 |
| 5 | 20 | 39012.751 | 38929.53 | 8217.138 | 8217.138 |
| 5 | 30 | 1580.923 | 0.0 | 0.0 | 0.0 |

The difference between the raw-reference and best-tie columns shows how much apparent fragility was just arbitrary tie selection.
The difference between best-tie and robust columns is the remaining speed-robustness trade-off. Zero differences are genuine findings, not failures to find a dramatic effect.
Full minimax improves on the best nominal-optimal tie in 4 of nine fixed-target comparisons. Robustness applies only to the three specified speed scenarios, not every intermediate speed or spatially varying congestion. Percentage regret was evaluated as an output metric, not optimised as an alternative objective.

## 7. Equity, geography and shortlist

cross_evaluation.csv includes lower-wealth population gains and coverage for every plan/scenario; tehsil_evaluation.csv reports geographic distribution.
Equity is evaluated, NOT constrained in the objective. A robust total-population plan is not automatically a fairer plan.
For three additions at the 20-minute target and baseline speeds (coverage columns are fractions):

| plan | additional_population | poorest_additional_population | poorest_coverage | lower_wealth_share_of_gain_pct |
| --- | --- | --- | --- | --- |
| k3_robust_speed_t20 | 11074.5926 | 10683.3619 | 0.8954 | 96.4673 |
| k3_tiebreak_speed_t20 | 19266.5835 | 14735.249 | 0.9004 | 76.4809 |

In the real-data three-site comparison, the lower-wealth share of gain is 96.5% for the robust plan versus 76.5% for the best nominal-optimal tie. However, the robust plan reaches fewer lower-wealth people in absolute terms (10,683 versus 14,735) and yields lower group coverage (89.54% versus 90.04%). A larger share of a smaller gain is not an unqualified equity improvement.

The robust plan's geographic breakdown in the same scenario:

| tehsil | additional_population | coverage |
| --- | --- | --- |
| Model Town | 0.0 | 0.9977 |
| Raiwind | 0.0 | 0.9802 |
| Kasur | 7571.8996 | 0.9679 |
| Pattoki | 3502.693 | 0.9819 |
| Kot Radha Kishan | 0.0 | 0.9809 |

candidate_shortlist.csv supplies coordinate-level model candidates for selected strategies. Coordinates are not approved construction sites.
Maps use the same geographic extent. Existing facilities are grey, nominal-optimal ties orange and speed-robust candidates blue.

## 8. Limitations and what the findings do not establish

- Mixed data vintages; a 2020 population surface is not current population.
- Official facility coordinates, duplicates, active operation and buffer completeness have not been independently validated.
- Straight access connectors are not observed access paths; nearest-segment attachment can still choose an inaccessible carriageway or disconnected road.
- Speeds lack independent observation; uniform multipliers are scenario tests, not traffic forecasts.
- No clinic capacity, staffing, opening hours, costs, land availability, competing providers or patient choice.
- BHU-only proximity is not total healthcare access. No walking or public-transport conclusions.
- The 500 m grid and built-up point sampling restrict the candidate universe; only discrete model optimality is certified.
- RWI is coarse, nearest-neighbour and not an individual-level poverty measure.
- Absolute minimax regret reflects a chosen risk preference. The three speed values are not exhaustive uncertainty.
- No causal health effects, admissions advantage, guaranteed novelty or field-ready investment recommendation is claimed.

## 9. Reproducibility and research contribution

Run python -m src.expansion.run --route --replay from the project directory to rebuild version 2 from existing prepared inputs.
Omit --route to reuse the routing file with identifier/geometry checks; this does not refresh the road snapshot. Checkpoints are invalidated when routing, population, design or solver code changes.
verification.json records hashes, environment, all saved-score checks and fresh-directory analytical replay of the three-site, 20-minute speed study.
The primary robust regret bound gap is effectively zero; the maximum saved robust/tie bound gap is 1.114502 modelled people in a secondary joint-stress case. Scenario-optimal status comes from SCIP; the original scenario wrapper substitutes the attained objective for its upper bound after OPTIMAL, so its zero stored gap is not an independent raw-bound check.
The small review ZIP is an output bundle, not a runnable research package. Use the repository or the separate reproducibility archive for code, tests, prepared spatial inputs and routing_v2.npz. Frozen-input replay, route rebuilding and source-data refresh are separate operations.
The old raw-data provenance and source attributions remain in reports/SOURCES.md and processed/reproducibility.json.
The contribution is a reproducible local expansion comparison and measured robustness trade-offs, not a new optimisation method.

## References

- Church and ReVelle (1974), [The maximal covering location problem](https://doi.org/10.1111/j.1435-5597.1974.tb00902.x).
- [Minmax regret location–allocation on a network under uncertainty](https://www.sciencedirect.com/science/article/abs/pii/S0377221706000865), established methodological precedent.
- [Measuring geographic access to health care: raster and network-based methods](https://pubmed.ncbi.nlm.nih.gov/22587023/), sensitivity to network, speed and population representation.
- [OSMnx nearest-edge documentation](https://osmnx.readthedocs.io/en/stable/user-reference.html#osmnx.distance.nearest_edges).
- [OR-Tools MIP](https://developers.google.com/optimization/mip/mip_example).

See REVIEW_CHECKLIST.md before making application, publication or policy claims.
