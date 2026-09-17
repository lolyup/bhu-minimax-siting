"""Generate a plain-language research handoff from computed outputs, never estimates."""
import json
import pandas as pd
import numpy as np
from src.solve.a_runtime import parser


def run(root):
    def read(name):
        return json.loads((root/'processed'/name).read_text(encoding='utf-8'))
    result=read('comparison.json'); facilities=read('facilities.meta.json')
    demand=read('demand.meta.json'); routes=read('travel_matrix.meta.json')
    destination=root/'reports'; destination.mkdir(exist_ok=True)
    ratio=result['current_pct_of_achievable']
    if ratio is None:
        lo,hi=result['current_pct_of_achievable_interval']; headline=f'{lo:.2f}–{hi:.2f}% (certified interval)'
    else: headline=f'{ratio:.2f}%'
    total=result['total_population']; gap=result['greedy_approximation_gap_pct']
    table=pd.read_csv(root/'processed/results_by_tehsil.csv')
    fit=pd.read_csv(root/'processed/objective_fit.csv')
    sensitivity=pd.read_csv(root/'processed/sensitivity.csv')
    from src.solve.a_runtime import inputs,write_json
    d,s,f,tt,actual,k,fixed=inputs(root); w=d['pop'].to_numpy(float)
    reachable=np.isfinite(tt).any(axis=1)
    union=float(w[(tt<=result['threshold_min']).any(axis=1)].sum())
    qa=dict(unreachable_cells=int((~reachable).sum()),unreachable_population=float(w[~reachable].sum()),
        candidate_union_coverage_population=union,optimum_covers_entire_reachable_union=bool(np.isclose(union,result['best_feasible_covered_pop'])),
        included_collocated_records=int(f.geometry.duplicated().sum()))
    write_json(root/'processed/research_qa.json',qa)
    # Avoid a nonessential tabulate dependency.
    def markdown(frame):
        return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+'\n'.join('| '+' | '.join(str(v) for v in row)+' |' for row in frame.itertuples(index=False,name=None))
    report=f'''# The Raiwind Transect: exploratory results

**Status: computed, reproducible, not field-validated. Do not present this as measured present-day access.**

## Main result

The recorded BHU inventory reaches **{headline} of achievable modelled coverage** at {result['threshold_min']:g} minutes.
Actual-inventory coverage is {100*result['actual_covered_pop']/total:.2f}% of retained population;
the best feasible placement covers {100*result['best_feasible_covered_pop']/total:.2f}%.
Solver status: **{result['solver_status']}**. Observed greedy approximation gap: {f'{gap:.4f}%' if gap is not None else 'not a single certified value; see comparison.json'}.
The denominator is {total:,.0f} modelled people, not a current census count.
There are {result['budget']} internal clinic slots and {result['fixed_buffer_facilities']} fixed buffer clinics.

## Interpretation

This is a same-budget relocation counterfactual, not a proposal to close clinics.
It models uncapacitated driving access, not walking, public transport, quality, opening hours or patient demand.
The five-tehsil corridor is not all of Lahore. Libraries and e-Khidmat centres are not included.
Mixed vintages (WorldPop 2020, WorldCover 2021, official inventory/OSM retrieved 2026) make this a scenario.
Only candidate-grid optimality is claimed, not continuous geographic optimality or buildability.

## Tehsil results

{markdown(table[['tehsil','pop','n_facilities','cov_actual','cov_optimal','gap_pts']].round(4))}

Each tehsil's counterfactual coverage comes from the globally selected sites, not a separate tehsil optimum.
Percentage-point gains are distinct from current coverage divided by achievable coverage.
The two cov_ columns are fractions, not percentages.

## Descriptive objective comparison

{markdown(fit[['objective','mean_dist_m','jaccard','population_weighted_jaccard','rank']].round(4))}

Lower nearest-site distance and higher covered-cell Jaccard overlap rank better.
This is resemblance between selected solutions, not an explanation of historical choices.

## Sensitivity results

{markdown(sensitivity[['case','cov_actual','cov_optimal','current_pct_lower','current_pct_upper','solver_status']].round(4))}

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

At this threshold the union of all candidates can cover {union:,.0f} people.
Does the best solution cover that entire union? **{qa['optimum_covers_entire_reachable_union']}**.
If yes, the budget is sufficient to saturate feasible coverage and many site sets can tie;
their distance-to-actual rankings are especially weak evidence for identifying an objective.
There are {qa['unreachable_cells']} cells ({qa['unreachable_population']:,.0f} people) with no finite candidate route,
including rejected long snaps and disconnected components. These people remain in the denominator.
The snapping rule rejects {routes['snapping']['candidates']['rejected_demand_snaps']} demand-cell snaps and
{routes['snapping']['actual']['rejected_site_snaps']} recorded clinic snaps. Review these before attributing any gap to siting.

## Robustness and reproducibility

See processed/sensitivity.csv and figures/b11_sensitivity.png for 15/20/30/45-minute and speed/connector scenarios.
Uniform population scaling changes counts but not percentages; it is not spatial uncertainty analysis.
See processed/reproducibility.json for source hashes and fresh-directory analytical replay.
This replay uses frozen model inputs; it is not independent-machine or independent-data validation.
The raw-source manifest is raw/terrain_sources.json. Large public inputs are rebuilt by the downloader rather than stored in Git.

## Outstanding validity checks

{facilities['source_records']} official source records yield {facilities['included']} included clinics;
{facilities['overlapping_tehsil_records']} included records touch overlapping source tehsils.
Unresolved coordinates are omitted and collocated records retained pending checks; both can affect the budget and headline.
No independent places file was supplied. OSM name/distance matches are not human verification.
No observed journey times have been supplied. Review routes and facility issues before making substantive claims.
Detailed input QA is retained in facilities.meta.json, demand.meta.json and travel_matrix.meta.json.
'''
    (destination/'RESULTS.md').write_text(report,encoding='utf-8')
    checklist='''# Your review and completion checklist

The automated A/B implementation is complete only when tests, the full run and replay pass.
The research is still provisional until the following human checks are complete.

1. Read RESULTS.md, the offline page person_a/site/index.html, tehsil results, sensitivity charts and source manifests.
2. Resolve every unresolved and collocated facility in interim/coordinate_duplicate_review.csv and bhu_geocoded.csv. Check active BHU status, precise entrance and duplicate source IDs. Never delete true separate clinics solely because coordinates coincide.
3. Fill interim/facility_review_queue.csv: accept/reject, your name, review date and evidence URL. Supply corrected_lat/corrected_lon where needed. Review buffer clinics as well; the original queue covers the regional inventory.
4. Inspect the three overlapping-tehsil clinic records and study-area boundaries. Agree a boundary assignment rule before treating tehsil comparisons as final.
5. Add your pre-existing places dataset as independent evidence, with source/date and stable IDs; rerun crosscheck. It must not determine the optimisation's candidate locations or be called independent if it derives from OSM.
6. Collect 20 genuinely independent same-mode travel-time observations using interim/speed_review_queue.csv. Record observed time in google_min (legacy column name; field timing is also allowed), observed_at and source. Do not copy model times into the observations. Run python -m src.solve.j2_speed_check --observations <file>.
7. Agree the scope: five-tehsil BHU corridor, driving, 20-minute baseline and 30-minute sensitivity. This does not study all Lahore, libraries or e-Khidmat centres.
8. Decide whether 2020 population is adequate. Before claims about current conditions, rerun with an appropriate newer population surface and document comparability; uniform population scaling is not a substitute.
9. Check land feasibility, capacity, staffing, opening hours and transport availability before interpreting suggested sites as practical recommendations.
10. After corrections, rerun strict validation and matrices: python -m src.run_study --reviews <completed-file> --matrices --replay. Do not use --exploratory for the reviewed release. Resolve every validation error; do not bypass it.
11. Have Person B inspect the terrain/border/RWI assumptions and Person A inspect the solver and candidate model. Each should independently explain actual/optimal coverage, greedy gap and solver bound gap.
12. Review publication rights/attributions and the GitHub diff. Keep raw API responses, large rasters and graph caches local. Credit Person B's existing commits and disclose automated assistance accurately.

No human review, field visit, independent-data validation, authorship claim or traffic calibration has been invented.
'''
    (destination/'REVIEW_CHECKLIST.md').write_text(checklist,encoding='utf-8')
    return destination/'RESULTS.md'

def main():
    a=parser(__doc__).parse_args(); print(run(a.root))

if __name__=='__main__': main()
