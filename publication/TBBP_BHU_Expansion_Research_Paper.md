Where should the next BHUs go

Reliable expansion planning for the Lahore and Kasur corridor

Ibrahim Haroon and Kashir ZamanThe Raiwind Transect project18 September 2026 | Exploratory computational case study

Abstract

This study asks where additional basic health units (BHUs) could improve modelled geographic access while retaining the existing clinic inventory. Across five tehsils in the Lahore and Kasur corridor, 145 recorded clinics remain fixed and 1,486 eligible new candidate locations are evaluated. Budgets of one, three and five additions are crossed with service targets of 15, 20 and 30 minutes and road-speed multipliers of 0.75, 1.00 and 1.25. Scenario-specific integer programming, a greedy heuristic and minimum worst-case absolute regret are compared. A further comparison selects the most robust plan among equally good baseline optima, separating arbitrary tie-breaking from a genuine coverage trade-off.

For three additions at the 20-minute target, minimum worst regret falls from 42,042 to 10,891 modelled people relative to the best baseline-optimal tie, a 74.1% reduction. Baseline expansion gain falls from 19,267 to 11,075, a 42.5% sacrifice. Greedy matches the recorded optimum in 17 of 18 multi-facility cases. The robust plan directs 96.5% of its baseline gain to the locally defined lower-wealth group, but reaches fewer people in that group than the baseline-optimal plan. These results describe geographic coverage under specified assumptions; they do not establish clinic capacity, land suitability, observed utilisation or health effects.

1 Research question and contribution

The question is: where should the next BHUs go, and how reliable are those choices when assumed travel speeds change? The analysis examines small, independent expansion alternatives. It does not estimate the number of clinics the corridor needs, relocate existing services or prescribe a phased construction programme.

Maximal covering location models are established tools for allocating a limited number of facilities [1]. Minimax regret is also an established decision criterion under uncertainty [2]. The contribution here is a reproducible local case study: it shows how routing representation, equally optimal baseline choices and the selected risk criterion affect expansion decisions. It does not claim a new optimisation algorithm.

Geographic access estimates can change materially with their network representation, speed assumptions and placement of population [3]. For this reason, the routing diagnosis and limitations are part of the results rather than an afterthought. The 20-minute target is the primary presentation; the other targets are sensitivity checks, not evidence of a different underlying policy question.


---

2 Study area and data

The study covers Model Town, Raiwind, Kot Radha Kishan, Pattoki and Kasur. It is a BHU-only analysis, not a complete assessment of Lahore healthcare. The fixed inventory includes 74 internal and 71 external-buffer clinic records, allowing nearby recorded clinics outside the boundary to contribute to coverage. Records are treated as existing services for modelling; their operation and coordinates have not been independently field-validated.

| Input | Representation | Important qualification |
| --- | --- | --- |
| Population | WorldPop 2020; 5,624 retained 500 m cells | 7,622,712 modelled people, not a current census |
| Built-up land | ESA WorldCover 2021 class 50 | Candidate screening, not land availability |
| Roads | OSM driving network snapshot from 2026 | Directed graph; observed speeds unavailable |
| Clinics | Punjab Health Department inventory | 145 fixed records; duplicates and coordinates require review |
| Boundaries | OCHA/HDX plus OSM tehsil geometry | Mixed sources; overlapping membership resolved by first match |
| Wealth | Meta relative wealth index at nearby tile centroids | Coarse area proxy, not household income |

Sources, licence acknowledgements and acquisition records are supplied with the repository [6-11]. Population is summed onto a metric grid, with cell centres used for boundary inclusion. Cells below five modelled people are excluded, removing about 160 people within the gridded boundary. Reprojection and boundary-cell treatment introduce aggregation effects; exact conservation of source population is not claimed.

Candidate and facility accounting

There are 1,641 site records: 145 existing clinics and 1,496 new grid candidates. The one-kilometre road-attachment screen rejects ten new candidates, leaving 1,486 eligible choices. It also rejects two existing clinic attachments. Thus 1,629 site records are attached: 143 existing plus 1,486 new. The two rejected existing records remain in the fixed inventory but provide no coverage through the model. This explains the apparent two-site discrepancy; it is not a deduplication operation.

Definition of the lower wealth group

Each retained demand cell receives the RWI value of its nearest available RWI point in the metric coordinate system. Local cell-count quantiles, with cutpoints 0.056 and 0.628, define three groups. Values equal to a cutpoint remain in the lower group, so tied values can make cell counts unequal. These are not national cutoffs and are not population-weighted thirds.

The lowest group contains 1,888 cells and 806,439 people, or 10.58% of retained population. No RWI values or group labels are missing in the frozen demand data. The original assignment provides no separate missing-value imputation rule; refreshed inputs would need a new check. Throughout this paper, lower wealth means this local area-level proxy, not a claim that each resident is poor.


---

3 Methods and experimental design

| Factor | Values | Interpretation |
| --- | --- | --- |
| New facilities | 1, 3, 5 | Independent cardinality budgets |
| Time target | 15, 20, 30 minutes | Alternative service standards |
| Road speed | 0.75, 1.00, 1.25 times baseline | Uncertainty scenarios without probabilities |

The design contains 27 budget-scenario cases. For each case, demand already covered by the fixed inventory is removed from the expansion objective. Coverage is binary: a cell is covered when at least one selected or existing clinic can be reached within the time target. Population is counted once even if several clinics cover it. Exactly k new sites are selected; candidate locations are hypothetical points, not approved parcels.

Travel time and attachment

Demand and site points project onto their nearest eligible physical road segment. Virtual nodes split segment costs in proportion to projected length while preserving direction and parallel/reverse arcs with matching geometry and endpoints. Self-loop edges remain in the graph but are excluded from attachment eligibility. A straight connector from each point to its road projection is traversed at 5 km/h; distances over 1 km are rejected. The connector is an assumption, not a verified entrance or legal access path.

For demand i, candidate j and speed multiplier s, travel time is road_seconds(i,j) / (60s) + connector_minutes(i,j). Only road travel changes with s. Uniform scaling leaves road-path ordering unchanged. This design does not represent road-specific congestion changes, closures or a separate walking network.

Optimisation and comparison

Let G_q(S) be the additional population covered by selected sites S in scenario q, and let G*_q be the maximum attainable gain for the same budget. The integer model maximises covered residual population subject to selecting k sites and permitting a demand cell to count only when a chosen site reaches it. OR-Tools with SCIP is used. A greedy comparator repeatedly selects the site with the greatest remaining marginal population gain.

The primary robust objective minimises max_q [G*_q - G_q(S)] across the three speeds at one fixed time target. Regret is an absolute number of modelled people. A tie-aware comparator solves the same regret problem while retaining the baseline-speed optimum, with a numerical allowance of 0.00001 people. This identifies whether resilience can improve without sacrificing baseline gain. Percentage regret is reported descriptively, but no percentage-regret objective is solved.

There are 27 integer plans, 27 greedy plans, nine fixed-target robust plans, nine baseline-optimal tie plans and three secondary joint-target stress plans: 75 plans evaluated under nine scenarios, or 675 evaluations. Joint-target plans are supplementary because changing a policy threshold is not the same as uncertain speed. Site sets at different budgets need not be nested.


---

4 Existing coverage and routing diagnosis

At baseline speeds and a 20-minute target, the fixed inventory covers 7,496,550 of 7,622,712 retained people, or 98.34%. This is modelled driving proximity to recorded BHUs. It is not the proportion receiving adequate healthcare. Approximately 126,162 people are uncovered; the mutually exclusive categories below explain the model accounting.

| Reason for modelled noncoverage | Cells | People | Share |
| --- | --- | --- | --- |
| Demand attachment exceeds 1 km | 185 | 52,641 | 41.7% |
| Attached but no finite route to a clinic | 29 | 36,270 | 28.7% |
| Finite route exceeds 20 minutes | 132 | 37,250 | 29.5% |

The 88,912 people with no finite route include all 52,641 people rejected at attachment. A further 36,270 are attached but have no finite directed route to an existing clinic. Together these groups account for 70.5% of baseline noncoverage. No person is counted in two rows, and all remain in the coverage denominator. A rejected demand attachment cannot gain coverage through ordinary candidate selection under the unchanged attachment rule.

![Figure 1. Existing coverage under each service target and road-speed multiplier. Targets are policy alternatives; speed multipliers are assumptions, not observed traffic distributions.](../expansion/figures/baseline_coverage.png)

The previous node-attached routing version estimated 96.52% coverage at this baseline. Segment attachment raises the estimate by a net 139,141 people, much more than the three-site nominal expansion gain of 19,267. This is a revision of representation, not an actual service improvement. The classifications do not establish whether noncoverage reflects genuine isolation, missing roads, coordinate error, boundary clipping or inaccessible connectors. Nearest geometry alone does not verify physical access [5].


---

5 The primary expansion trade off

For three additions and a 20-minute target, the robust plan protects against the slow-speed scenario by giving up gain in both the baseline and faster scenarios. The appropriate comparison is the best baseline-optimal tie, not whichever equally optimal site set the solver happened to return first.

| Road speed | Best baseline-optimal tie | Minimum worst regret |
| --- | --- | --- |
| 0.75 times baseline | 15,898 | 50,542 |
| Baseline | 19,267 | 11,075 |
| 1.25 times baseline | 18,885 | 7,993 |

Additional modelled people covered beyond the existing inventory. The scenario-specific best attainable gains are approximately 57,940, 19,267 and 18,885 respectively. All numbers refer to the same three-site budget.

![Figure 2. The robust plan gains substantially more in the slow scenario but less in the other two. This is a comparison of a stated decision criterion, not evidence that one plan is universally better.](../expansion/figures/paper_tradeoff.png)

The best baseline-optimal tie has maximum regret of 42,042 people; the minimum-regret plan reduces it to 10,891, a 74.1% reduction. The price is 8,192 people of baseline gain, or 42.5% of what the expansion could otherwise add. Comparing that sacrifice only with the full regional population would obscure its scale relative to the investment being considered.

For one addition at the 20-minute target, the robust site adds zero baseline coverage. Existing clinics already cover its relevant demand at baseline speed, but that protection disappears when travel slows. The result is internally coherent under minimax regret, yet it would be unattractive to a decision-maker whose priority is immediate baseline gain. No construction recommendation follows without agreeing the risk criterion.


---

6 Distribution of the expansion gain

Equity and geography are evaluated after optimisation, not imposed as constraints. For the three-site, 20-minute comparison at baseline speed, the robust plan has a larger lower-wealth share of its own gain but reaches fewer lower-wealth people in total.

| Measure | Best baseline tie | Robust plan |
| --- | --- | --- |
| Additional people | 19,267 | 11,075 |
| Lower-wealth additional people | 14,735 | 10,683 |
| Lower-wealth share of gain | 76.5% | 96.5% |
| Total lower-wealth group coverage | 90.04% | 89.54% |

The 96.5% figure is a concentration measure, not proof of improved equity. The robust plan gives up about 4,052 lower-wealth people of baseline gain. Its additional baseline coverage occurs in Kasur (7,572 people) and Pattoki (3,503); Model Town, Raiwind and Kot Radha Kishan gain zero in this scenario. This distribution is conditional on the baseline: it should not be extended to every speed assumption.

![Figure 3. Three hypothetical robust sites for the 20-minute target, with newly covered demand at baseline speed. Labels are candidate IDs; gold point size scales with the square root of population. Grey points are existing clinic records. Map projection: UTM zone 43N. Basemap boundaries: OCHA/HDX and OpenStreetMap contributors.](../expansion/figures/paper_map.png)

Selected sites are screening outputs. Built-up land, a nearby road and a favourable objective score do not establish entrance access, ownership, legal permission, staffing or suitability for construction. The accompanying shortlist retains explicit hypothetical-site warnings. The analysis does not equate robustness across speeds with geographic balance across tehsils.


---

7 Sensitivity and algorithmic results

| New BHUs | Target min | Best tie regret | Robust regret | Baseline gain lost |
| --- | --- | --- | --- | --- |
| 1 | 15 | 7,358 | 7,358 | 0 |
| 1 | 20 | 30,479 | 7,572 | 7,572 |
| 1 | 30 | 451 | 451 | 0 |
| 3 | 15 | 10,984 | 10,984 | 0 |
| 3 | 20 | 42,042 | 10,891 | 8,192 |
| 3 | 30 | 3,544 | 3,544 | 0 |
| 5 | 15 | 31,025 | 14,018 | 14,018 |
| 5 | 20 | 38,930 | 8,217 | 8,217 |
| 5 | 30 | 0 | 0 | 0 |

Worst regret and baseline sacrifice in modelled people for each independent budget and fixed target. Regret is calculated against the scenario-specific optimum for the same budget. Values are rounded to the nearest person.

Full minimax improves on the best baseline-optimal tie in four of nine comparisons, and ties it in five. At one addition and 15 minutes, better selection among baseline-optimal ties reduces worst regret from 73,115 to 7,358 without losing baseline gain. Different sites alone do not establish unavoidable fragility.

Greedy versus integer optimisation

Greedy matches the recorded optimum in 26 of 27 cases. Nine are necessarily exact one-site cases. The informative multi-site result is 17 matches in 18 cases; the largest observed gap is 0.109% of achievable gain. This is an empirical comparison, not a general guarantee or a new approximation theorem.

An unusually large geographic gain

At 15 minutes and speed 0.75, one site newly covers 991,982 modelled people in 241 Model Town cells. A direct matrix check reproduces this dense cluster crossing a hard threshold. The model assumes unlimited capacity: this is not a claim that one BHU could treat nearly one million people. Geographic accessibility and sufficient service availability are distinct [4].

Solver status and numerical precision

All 48 integer, robust and tie-selection runs reported OPTIMAL under solver tolerances. The primary three-site robust bound gap is effectively zero. The largest saved robust/tie objective-minus-bound gap is 1.114502 modelled people in a secondary three-site joint-stress run. The scenario wrapper stores the attained objective as its bound after OPTIMAL, so those zero stored gaps are not independent raw-bound measurements. Status labels should not be read as exact arithmetic proofs. Numerical optimisation uses tolerances [12].


---

8 Interpretation limits and reproducibility

The main finding is a decision trade-off: protection against the specified slower-speed scenario can require a substantial sacrifice in baseline expansion gain. The finding remains after optimising among baseline ties. It is not evidence that current siting is irrational, that the robust sites are ready to build, or that the corridor needs exactly one, three or five more clinics.

Limits that affect interpretation

The data combine population from 2020, built-up land from 2021 and road/inventory snapshots from 2026. The model does not estimate present-day population growth. It omits capacity, staffing, opening hours, costs, competing providers, patient choice and access to vehicles. Its results are neither utilisation forecasts nor causal estimates of health improvement. Uniform speed multipliers lack independent calibration.

Straight connectors may cross barriers or join inaccessible carriageways. Two existing clinic attachments are rejected; other coordinate errors, collocated records, road omissions and country clipping may affect coverage. The 500 m demand grid and discrete candidate screen limit spatial precision. The RWI proxy cannot resolve household poverty. No field observation or independent route measurement is claimed.

The robust result covers only the three selected speed scenarios. It is not a guarantee over every intermediate speed, heterogeneous congestion or road closures; regret need not vary monotonically even if coverage does. Absolute rather than percentage regret is a chosen risk preference. The independent budget solutions are not a staged rollout because previously selected new sites are not locked into later budgets.

What can be reproduced

The repository and separate reproduction archive contain source, tests, dependency specifications, prepared spatial inputs, the frozen routing matrix, saved plans and provenance records. The smaller review ZIP contains outputs only. From the nested TBBP directory, install the project requirements and run python -m src.expansion.run --replay for frozen-input analysis and score verification. Run python -m pytest -q for the tests. The latest run passes 38 tests; warnings are dependency deprecations rather than failures.

Adding --route rebuilds routing only when the excluded large road graph is available. Downloading current sources is a separate operation described in the repository and may change results. A source refresh is not a reproduction of the frozen study. File hashes identify saved artefacts, but platform line-ending changes can invalidate code fingerprints and trigger fresh solves.

The verification procedure rechecks all 75 plan sets and 675 scenario gains, budget/site mappings, robust regret calculations, and coverage monotonicity. A fresh temporary directory reproduces the three scenario optima and the robust objective for three additions at 20 minutes. It reuses the frozen travel matrix: it is not an independent road reconstruction, machine replication or field validation.

Conclusion

Within this exploratory model, robust expansion reduces exposure to adverse speed assumptions at a measurable baseline cost. Equally optimal baseline choices sometimes remove apparent fragility entirely. These are useful, bounded findings for a local computational case study. Real investment decisions would require independent access, facility, capacity and land checks that this paper does not claim to provide.


---

References and research transparency

[1] Church, R. and ReVelle, C. (1974). The maximal covering location problem. Papers in Regional Science, 32, 101-118. Source.

[2] Conde, E. (2007). Minmax regret location-allocation problem on a network under uncertainty. European Journal of Operational Research, 179(3), 1025-1039. Demand-uncertainty precedent; not the identical speed-scenario model used here. Source.

[3] Delamater, P. L., Messina, J. P., Shortridge, A. M. and Grady, S. C. (2012). Measuring geographic access to health care: raster and network-based methods. International Journal of Health Geographics, 11, 15. Source.

[4] World Health Organization. AccessMod: geographic access to health care. Accessibility and capacity-aware coverage are distinct analyses. Source.

[5] OSMnx documentation. Distance and nearest-edge functions. Source.

[6] WorldPop. Population data and methods. Pakistan 2020 constrained UN-adjusted counts used here. Source.

[7] Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200. Source.

[8] OpenStreetMap contributors. Road and boundary data; Open Database Licence. Source.

[9] OCHA/HDX. Pakistan administrative boundaries. Source.

[10] Meta/HDX. Relative Wealth Index. Source.

[11] Punjab Health Department. Basic Health Units directory. Source.

[12] Google OR-Tools. Solver API documentation on absolute and relative optimality gap tolerances. Source.

Authorship and assistance

Ibrahim Haroon and Kashir Zaman are credited as the project authors. The repository preserves the original two-person division between facility/optimisation work and terrain/data preparation. Specific individual contribution statements should be agreed by both authors before submission; this report does not infer who personally wrote or verified each component.

OpenAI Codex provided substantial assistance with implementation, debugging, automated testing, analysis execution, interpretation, literature checks and preparation of this report. This is AI-assisted research, not unaided human coding. The authors remain responsible for understanding, reviewing and approving the claims. Supplied critiques informed reporting corrections; they are not represented as journal peer review. No fieldwork, interviews or independent clinical validation are claimed.

Data acknowledgement: WorldPop; ESA WorldCover project 2021, containing modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium; OpenStreetMap contributors; Punjab Health Department; OCHA/HDX; Meta RWI. Source-specific reuse conditions apply. Detailed manifests and source URLs are retained in the repository.

Code and supporting records: github.com/lolyup/TBBP. The computational baseline is commit f370af2; this paper adds reporting and audit clarifications without new scenario solves. This is an exploratory project report, not a peer-reviewed publication.
