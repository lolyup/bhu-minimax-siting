"""Scientific figures, offline HTML and a human-readable version-2 research report."""
from pathlib import Path
import json,html
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.expansion.routing import load,THRESHOLDS,SPEEDS,BUDGETS
from src.solve.a_runtime import bools,write_json

def md(frame):
    return '| '+' | '.join(map(str,frame.columns))+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in frame.itertuples(index=False,name=None))

def run(root):
    root=Path(root); out=root/'expansion'; figdir=out/'figures'; figdir.mkdir(exist_ok=True)
    from src.expansion.publication_audit import run as audit_run
    audit=audit_run(root)
    d,s,f,road,connector,ds,ss=load(root); pop=d['pop'].to_numpy(float)
    existing=np.flatnonzero(bools(s.is_existing))
    cases=pd.read_csv(out/'scenario_solutions.csv'); ev=pd.read_csv(out/'cross_evaluation.csv')
    robust=pd.read_csv(out/'robust_speed_summary.csv'); baseline=pd.read_csv(out/'baseline_scenarios.csv')
    plans=json.loads((out/'plans.json').read_text())['plans']; design=json.loads((out/'scenario_design.json').read_text())
    status=json.loads((out/'study_status.json').read_text()); routing=json.loads((out/'routing_meta.json').read_text())
    times=road.astype(float)/60+connector; current=(times[:,existing]<=20).any(axis=1)
    nearest=times[:,existing].min(axis=1)
    change=dict(v2_actual_covered_population=float(pop[current].sum()),v2_actual_coverage=float(pop[current].sum()/pop.sum()),
        v2_unreachable_actual_population=float(pop[~np.isfinite(nearest)].sum()),
        v2_rejected_demand_cells=int((ds>1000).sum()),v2_rejected_demand_population=float(pop[ds>1000].sum()),
        note='Model version comparison, NOT a real-world improvement. Neither inventory nor connector routes are field validated.')
    old_path=root/'processed/tt_actual.npz'
    if old_path.exists():
        with np.load(old_path,allow_pickle=False) as z:
            if np.array_equal(z['cell_ids'],d.cell_id):
                old=(z['matrix']<=20).any(axis=1)
                change.update(v1_actual_covered_population=float(pop[old].sum()),v1_actual_coverage=float(pop[old].sum()/pop.sum()),
                    changed_from_uncovered_to_covered=float(pop[~old&current].sum()),
                    changed_from_covered_to_uncovered=float(pop[old&~current].sum()))
    write_json(out/'baseline_version_comparison.json',change)
    def finish(fig,name):
        fig.text(.015,.008,'Exploratory model | 2020 population | assumed driving speeds | unverified facility/land feasibility',fontsize=8,color='#555555')
        fig.tight_layout(rect=(0,.035,1,1)); fig.savefig(figdir/f'{name}.png',dpi=150)
        fig.savefig(figdir/f'{name}.svg'); plt.close(fig)
        path=figdir/f'{name}.svg'; path.write_text('\n'.join(v.rstrip() for v in path.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8')
    colors=['#bc5e32','#246b82','#6f709c']
    fig,ax=plt.subplots(figsize=(8,4.5))
    for color,speed in zip(colors,SPEEDS):
        q=baseline[baseline.speed_scale==speed].sort_values('threshold_min')
        ax.plot(q.threshold_min,100*q.existing_coverage,marker='o',color=color,label=f'Speed x{speed:g}')
    ax.set(xlabel='Service target (minutes)',ylabel='Existing population coverage (%)',title='Coverage depends on target and speed assumptions',xticks=THRESHOLDS,ylim=(0,102))
    ax.legend(); ax.grid(alpha=.15); finish(fig,'baseline_coverage')
    fig,axes=plt.subplots(1,3,figsize=(13,4.5),sharey=True)
    for ax,k in zip(axes,BUDGETS):
        q=robust[robust.budget==k]; x=np.arange(3); width=.25
        ax.bar(x-width,q.reference_worst_regret/1000,width,label='One nominal optimum',color='#9cabb6')
        ax.bar(x,q.best_nominal_tiebreak_worst_regret/1000,width,label='Best nominal-optimal tie',color='#bc5e32')
        ax.bar(x+width,q.robust_worst_regret/1000,width,label='Minimax plan',color='#246b82')
        ax.set(xticks=x,xticklabels=q.threshold_min,title=f'Add {k} BHU'+('s' if k>1 else ''),xlabel='Service target (minutes)')
    axes[0].set_ylabel('Worst loss versus scenario optimum\n(thousand additional people)')
    axes[-1].legend(fontsize=8); finish(fig,'robust_regret')
    fig,axes=plt.subplots(1,3,figsize=(14,4.5))
    for ax,k in zip(axes,BUDGETS):
        for key,label,color in [(f'k{k}_exact_t20_s100','Nominal optimum','#9cabb6'),
                (f'k{k}_tiebreak_speed_t20','Best nominal-optimal tie','#bc5e32'),(f'k{k}_robust_speed_t20','Minimax plan','#246b82')]:
            q=ev[(ev.plan==key)&(ev.threshold_min==20)].sort_values('speed_scale')
            ax.plot(q.speed_scale,q.additional_population/1000,marker='o',label=label,color=color)
        ax.set(title=f'Add {k}: 20-minute target',xlabel='Road-speed multiplier',xticks=SPEEDS)
        ax.grid(alpha=.15)
    axes[0].set_ylabel('Additional modelled people covered (thousands)'); axes[-1].legend(fontsize=8)
    finish(fig,'twenty_minute_tradeoff')
    area=gpd.read_file(root/'processed/study_area.gpkg',layer='tehsils').to_crs(32643)
    sm=s.to_crs(32643); fm=f.to_crs(32643); bounds=area.total_bounds
    fig,axes=plt.subplots(1,3,figsize=(13,6))
    for ax,k in zip(axes,BUDGETS):
        area.boundary.plot(ax=ax,color='#adb7bf',linewidth=.6)
        fm.plot(ax=ax,color='#bdc7cd',markersize=7,label='Existing BHUs')
        for key,color,marker,label in [(f'k{k}_tiebreak_speed_t20','#bc5e32','o','Nominal-optimal tie'),
                (f'k{k}_robust_speed_t20','#246b82','x','Speed-robust')]:
            chosen=sm[sm.site_id.isin(plans[key]['site_ids'])]
            chosen.plot(ax=ax,color=color,marker=marker,markersize=65,label=label)
            for row in chosen.itertuples(): ax.annotate(str(row.site_id),(row.geometry.x,row.geometry.y),fontsize=7,xytext=(4,4),textcoords='offset points')
        ax.set(xlim=(bounds[0]-2000,bounds[2]+2000),ylim=(bounds[1]-2000,bounds[3]+2000),title=f'Add {k}: candidate locations')
        ax.set_axis_off()
    axes[-1].legend(loc='lower right',fontsize=7); finish(fig,'candidate_maps')
    reference=cases[cases.scenario=='t20_s100'][['budget','actual_covered_pop','optimal_gain','greedy_gain','greedy_gap_pct']].copy()
    primary=robust[robust.threshold_min==20].copy()
    brief=primary[['budget','best_nominal_tiebreak_worst_regret','robust_worst_regret','reference_cost_of_robustness']]
    full=robust[['budget','threshold_min','reference_worst_regret','best_nominal_tiebreak_worst_regret','robust_worst_regret','reference_cost_of_robustness']]
    equity=ev[(ev.plan.isin(['k3_tiebreak_speed_t20','k3_robust_speed_t20'])) & (ev.scenario=='t20_s100')][['plan','additional_population','poorest_additional_population','poorest_coverage']]
    equity=equity.copy()
    equity['lower_wealth_share_of_gain_pct']=100*equity.poorest_additional_population/equity.additional_population.replace(0,np.nan)
    geography=pd.read_csv(out/'tehsil_evaluation.csv')
    geography=geography[(geography.plan=='k3_robust_speed_t20') & (geography.scenario=='t20_s100')][['tehsil','additional_population','coverage']]
    main=primary[primary.budget==3].iloc[0]
    reduction=main.best_nominal_tiebreak_worst_regret-main.robust_worst_regret
    all_good=status['all_scenario_optima_certified'] and status['all_robust_optima_certified']
    report=f'''# Where should the next BHUs go?

## Reliable expansion planning for the Lahore–Kasur corridor

**Version 2 — completed computational case study; exploratory, not field-validated.**

## Abstract

We hold {len(existing)} recorded BHUs fixed and optimise additions of one, three or five facilities across five tehsils.
Three service targets (15, 20 and 30 minutes) and three road-speed multipliers (0.75, 1 and 1.25) create 27 budget–scenario combinations.
We compare greedy expansion, scenario-specific integer optima and minimax-regret expansion. We additionally find the most robust plan among nominally optimal ties, so arbitrary solver tie-breaking is not mistaken for an unavoidable trade-off.
All scenario, robust and tie-break runs reported solver status OPTIMAL: **{all_good}**, subject to solver tolerances, not a claim of literal zero bound gaps.
The study evaluates {len(plans)} plans in nine travel scenarios ({len(ev)} cross-evaluations).

At the 20-minute target with three additions, the best nominal-optimal tie has a worst-case shortfall of {main.best_nominal_tiebreak_worst_regret:,.0f} additional people against the speed-specific optima.
The unconstrained minimax plan reduces this to {main.robust_worst_regret:,.0f}, a reduction of {reduction:,.0f}, while giving up {main.reference_cost_of_robustness:,.0f} additional people under baseline speeds.
These are modelled coverage differences, not observed patients, avoided illness or predicted utilisation.
The regret reduction is {100*reduction/main.best_nominal_tiebreak_worst_regret:.1f}%, while the baseline sacrifice is {100*main.reference_cost_of_robustness/main.reference_gain:.1f}% of achievable expansion gain. The robust plan is preferred only under the stated absolute worst-regret criterion.

## 1. Scope and inputs

Model Town, Raiwind, Kot Radha Kishan, Pattoki and Kasur; BHUs only, not all Lahore healthcare.
The retained demand is {pop.sum():,.0f} people in {len(d):,} 500 m cells, from WorldPop 2020.
Candidate built-up locations use WorldCover 2021. Roads and the official facility inventory were retrieved in 2026.
There are {design['eligible_new_candidates']} eligible new grid candidates after the 1 km segment-attachment screen.
All existing facilities, including external-buffer clinics, remain fixed. No closures or relocations are proposed.
Poorest-group outcomes use nearest-point relative wealth, not measured household poverty or transport ownership.
The group is defined by the lowest local retained-cell RWI tercile, not national or population-weighted thirds. Equal values stay together. It contains {audit['wealth']['lower_group_cells']:,} cells and {audit['wealth']['lower_group_population']:,.0f} people ({100*audit['wealth']['lower_group_population_share']:.2f}% of retained population). The frozen inputs contain {audit['wealth']['missing_tercile']} missing group assignments; no population is dropped for missing group labels. The original nearest-point assignment has no documented missing-RWI imputation rule; future inputs require a fresh missing-value check.
The budgets are independent alternatives, not a nested phased rollout.

## 2. Corrected routing and version change

The previous version attached points to simplified road nodes. Version 2 projects onto the nearest eligible physical road segment and introduces partial-edge attachment nodes.
Identical reverse and parallel road geometries with the same graph endpoints are split together; original directions and costs are retained.
Road time scales with speed; straight off-network connectors remain at 5 km/h. Attachments over 1 km are unreachable, not zero-time.
The method excludes self-loops from attachment eligibility, uses one closest physical segment, and resolves exact ties by stable order. It does not verify entrances or whether a straight connector crosses a canal, railway, wall or restricted land.
Partial edge costs are proportional to projected geometric length; within-edge speeds are assumed uniform.

At baseline speeds and 20 minutes, existing recorded facilities cover **{100*change['v2_actual_coverage']:.2f}%** of retained population under version 2.
Rejected demand attachments: **{change['v2_rejected_demand_cells']}**. Population with no finite route to an actual clinic: **{change['v2_unreachable_actual_population']:,.0f}**.
The no-finite-route count INCLUDES {audit['noncoverage']['attachment_rejected']['population']:,.0f} people with rejected attachments. The mutually exclusive remaining categories are {audit['noncoverage']['attached_no_finite_route']['population']:,.0f} attached people without a finite route and {audit['noncoverage']['finite_route_over_20']['population']:,.0f} people with a finite route exceeding 20 minutes. These are model classifications, not confirmed causes of isolation.
The 1,629 attached-site total comprises 143 attached existing sites plus 1,486 eligible new sites. Two of the 145 existing records fail the 1 km attachment rule and remain fixed with no modelled coverage; this is NOT a coordinate deduplication. Their IDs are in publication_audit.json.
See baseline_version_comparison.json for the comparison to version 1. A changed estimate is not a real improvement in healthcare.
The older 98.74% actual/achievable ratio concerns a relocation model with different routing and must not be substituted for this expansion study's findings.

## 3. Experimental design and mathematical objective

Factors: additional sites k in {{1,3,5}}; target T in {{15,20,30}} minutes; road-speed multiplier s in {{0.75,1,1.25}}.
Travel time t_ij(s) = road_seconds_ij / (60*s) + connector_minutes_ij.
Thresholds are policy choices, not random states. Speeds are sensitivity assumptions, not empirically estimated distributions. No probabilities are assigned to scenarios.
Identical coverage scenario pairs found: {len(design['equivalent_coverage_scenarios'])}; see scenario_design.json.

For each scenario q, subtract population already covered by the fixed inventory. Let a_ijq indicate candidate coverage and w_iq be the remaining population weight.
Choose exactly k new sites x_j, with y_iq <= sum_j a_ijq*x_j. The scenario optimum G*_q maximises sum_i w_iq*y_iq.
Greedy repeatedly selects the greatest additional uncovered population. Its observed gain gap is evaluated against G*_q.
The robust model minimises z subject to z >= G*_q - sum_i w_iq*y_iq for each selected scenario and the same cardinality/coverage constraints.
Primary robust plans use three speeds at ONE fixed target. Secondary joint-stress plans use all nine target/speed combinations and are labelled separately.
Absolute regret is measured in additional modelled people, not money. This criterion can prioritise difficult scenarios with large potential gains; it is not the only defensible risk preference.

For the tie-aware comparator, additionally require baseline-speed gain to remain at its certified optimum. Minimise worst speed regret within that nominal-optimal set.
Different coordinates are not evidence of worse performance; cross-evaluation and this tie-aware comparator distinguish interchangeable sites from actual trade-offs.

## 4. Reference results: 20 minutes, baseline speeds

{md(reference.round(3))}

All gains are additional people beyond the fixed inventory. Greedy gaps are percentages of achievable additional gain, not total population.
Across all 27 cases, the largest observed greedy gap is {cases.greedy_gap_pct.max():.3f}%; greedy matches the optimum in {int((cases.greedy_gap_pct.abs()<1e-6).sum())} cases. This is an empirical comparison on these inputs, not a new approximation guarantee.
The nine one-site cases are necessarily exact for exhaustive marginal-gain greedy. The informative multi-site comparison is {int(((cases.budget>1)&(cases.greedy_gap_pct.abs()<1e-6)).sum())} matches out of 18.
At 15 minutes and speed x0.75, one site adds {audit['large_gain_case']['population']:,.0f} modelled people across {audit['large_gain_case']['cells']} cells, all in Model Town in the real-data run. This is a hard-threshold geographic result with unlimited facility capacity, NOT a claim that one BHU can serve that many people.

## 5. Primary robustness results at 20 minutes

{md(brief.round(3))}

The cost of robustness is lost baseline-speed coverage relative to the nominal optimum; it is not a construction cost.
For one addition, inspect whether the robust site's baseline gain is zero: a minimax recommendation may prioritise protection against slower travel over immediate baseline gains. It should not be adopted without agreeing the decision criterion.

## 6. All fixed-target speed comparisons

{md(full.round(3))}

The difference between the raw-reference and best-tie columns shows how much apparent fragility was just arbitrary tie selection.
The difference between best-tie and robust columns is the remaining speed-robustness trade-off. Zero differences are genuine findings, not failures to find a dramatic effect.
Full minimax improves on the best nominal-optimal tie in {int((robust.robust_reduction_vs_best_nominal_tiebreak>1e-3).sum())} of nine fixed-target comparisons. Robustness applies only to the three specified speed scenarios, not every intermediate speed or spatially varying congestion. Percentage regret was evaluated as an output metric, not optimised as an alternative objective.

## 7. Equity, geography and shortlist

cross_evaluation.csv includes lower-wealth population gains and coverage for every plan/scenario; tehsil_evaluation.csv reports geographic distribution.
Equity is evaluated, NOT constrained in the objective. A robust total-population plan is not automatically a fairer plan.
For three additions at the 20-minute target and baseline speeds (coverage columns are fractions):

{md(equity.round(4))}

In the real-data three-site comparison, the lower-wealth share of gain is 96.5% for the robust plan versus 76.5% for the best nominal-optimal tie. However, the robust plan reaches fewer lower-wealth people in absolute terms (10,683 versus 14,735) and yields lower group coverage (89.54% versus 90.04%). A larger share of a smaller gain is not an unqualified equity improvement.

The robust plan's geographic breakdown in the same scenario:

{md(geography.round(4))}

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
The primary robust regret bound gap is effectively zero; the maximum saved robust/tie bound gap is {max(audit['solver_bound_gaps'].values()):.6f} modelled people in a secondary joint-stress case. Scenario-optimal status comes from SCIP; the original scenario wrapper substitutes the attained objective for its upper bound after OPTIMAL, so its zero stored gap is not an independent raw-bound check.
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
'''
    (out/'REPORT.md').write_text(report,encoding='utf-8')
    checklist='''# What you need to do now

The computational work is complete when the saved solver status, tests and verification all pass. The project remains a desk-based, exploratory case study.

1. Read REPORT.md and open index.html. Use the version-2 expansion findings, not the older relocation headline. Review the cost of robustness as well as its benefit.
2. Personally understand fixed versus new clinics, three factors/27 combinations, greedy versus exact, absolute minimax regret, policy thresholds versus speed uncertainty, and why tied site sets can be equally good.
3. Review candidate_shortlist.csv as hypothetical locations. Check legal access, entrance, available land and service needs before calling any coordinate suitable for construction. No site visits or interviews are claimed.
4. Review the original unresolved coordinates, collocated clinics and overlapping boundaries. They remain documented in interim/ and the original reports/REVIEW_CHECKLIST.md; the routing correction did not validate them.
5. Obtain an independent technical critique if possible: a teacher, GIS researcher, transport planner or public-health researcher. Show the limitations and code, not just the headline.
6. If you want real-world planning claims, collect independent route observations and facility confirmation. The existing queues remain available. Without them, explicitly say modelled access and scenario analysis.
7. Decide whether 2020 population is adequate for the intended claim. Do not call these current population counts. More recent inputs require a documented rerun.
8. Do not claim robustness implies fairness: inspect poorest-group and tehsil tables. Do not infer poverty, car ownership or health outcomes at individual level.
9. Credit Person B's terrain work and disclose substantial AI-assisted implementation. Explain what you personally decided, checked, learned and contributed. Do not claim unaided authorship of all code.
10. For an application, prepare a short explanation of the question, one confirmed finding, one limitation, and the routing/tie-breaking issues you learned to handle. No admissions outcome is promised.

Before an externally actionable recommendation, this model still needs facility/route validation, current demographic justification, land/entrance checks, capacity/staffing consideration and a cost assessment. These are not being marked completed.
'''
    (out/'REVIEW_CHECKLIST.md').write_text(checklist,encoding='utf-8')
    style='body{font:17px/1.6 system-ui;color:#20313e;background:#f5f7f9;margin:0}main{max-width:1100px;margin:auto;padding:36px 24px}h1{font-size:42px;line-height:1.15}h2{margin-top:36px}.warning{padding:20px;background:#fff0d9;border-left:5px solid #bc5e32}table{border-collapse:collapse;font-size:14px;background:white}td,th{padding:10px;border-bottom:1px solid #dae1e6;text-align:left}.scroll{overflow:auto}svg{width:100%;height:auto}figure{margin:25px 0;background:white;padding:12px}a{color:#246b82}.metric{font-size:23px;font-weight:600}footer{font-size:14px;margin-top:40px}'
    body=f'<h1>Where should the next BHUs go?</h1><p>Reliable expansion planning for the Lahore–Kasur corridor</p><div class="warning"><strong>Exploratory computational study—not field-validated.</strong> 2020 population, 2021 built-up land and 2026 road/inventory snapshots. Candidate sites are not approved construction locations.</div><h2>The finding: robustness has a price</h2><p class="metric">For three additions at a 20-minute target: worst speed regret falls from {main.best_nominal_tiebreak_worst_regret:,.0f} to {main.robust_worst_regret:,.0f} people, compared with the best nominal-optimal tie.</p><p>The robust plan sacrifices {main.reference_cost_of_robustness:,.0f} additional people at baseline speeds. These are modelled population coverage differences, not patients treated.</p><h2>What was tested</h2><p>Three budgets × three targets × three speed assumptions: 27 cases. Existing clinics remain open. We compare greedy, exact and minimax plans, and explicitly check equally optimal baseline alternatives. All optima certified: {all_good}.</p>'
    body=body.replace('All optima certified:', 'All solver statuses OPTIMAL within tolerances:')
    body+=f'<p>This is a {100*reduction/main.best_nominal_tiebreak_worst_regret:.1f}% regret reduction at a cost of {100*main.reference_cost_of_robustness/main.reference_gain:.1f}% of baseline expansion gain. Robustness covers only the three tested speeds.</p>'
    body+='<h2>20-minute speed robustness</h2><div class="scroll">'+brief.rename(columns={'budget':'New BHUs','best_nominal_tiebreak_worst_regret':'Best nominal tie regret (people)','robust_worst_regret':'Robust regret (people)','reference_cost_of_robustness':'Baseline gain sacrificed (people)'}).round(1).to_html(index=False,border=0)+'</div>'
    for name,title in [('baseline_coverage','The baseline depends on assumptions'),('robust_regret','Separate arbitrary ties from real trade-offs'),('twenty_minute_tradeoff','How each plan performs across speeds'),('candidate_maps','Model candidates, not approved sites')]:
        svg=(figdir/f'{name}.svg').read_text(encoding='utf-8'); svg=svg[svg.index('<svg'):]
        svg=svg.replace('<svg ',f'<svg role="img" aria-label="{html.escape(title)}" ',1)
        body+=f'<h2>{title}</h2><figure>{svg}</figure><p><a href="figures/{name}.png">Open full-size figure</a></p>'
    body+=f'<h2>Routing correction</h2><p>Points now attach along eligible road segments with directional partial-edge costs. Existing 20-minute coverage is {100*change["v2_actual_coverage"]:.2f}% under the new model. This is a revised estimate, not an actual service improvement. Straight connectors, entrance access and facility records still need independent validation.</p><h2>Limits</h2><p>No capacity, staffing, costs, observed congestion, land availability or patient behaviour is represented. Absolute worst-case regret is one risk preference, not an objectively correct policy. Robustness does not guarantee fairness. The study is not methodologically unprecedented.</p><p>Read REPORT.md, REVIEW_CHECKLIST.md, verification.json and the CSV results alongside this page. The original relocation study is a separate historical version.</p><footer>Data: WorldPop; © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium; OpenStreetMap contributors, ODbL; Punjab Health Department; OCHA/HDX; Meta RWI. Full sources and licence notes are in reports/SOURCES.md. No external scripts or paid services.</footer>'
    body+='<p><a href="REPORT.md">Full report</a> | <a href="REVIEW_CHECKLIST.md">Review checklist</a> | <a href="cross_evaluation.csv">All scenario results</a> | <a href="https://github.com/lolyup/TBBP">Code and source documentation</a></p>'
    (out/'index.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BHU expansion: robust planning</title><style>{style}</style></head><body><main>{body}</main></body></html>',encoding='utf-8')
    return out/'REPORT.md'
