"""27 predeclared expansion cases, speed-only robust plans and joint stress tests."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
import geopandas as gpd
from src.solve.a_runtime import bools,write_json
from src.solve.a_mclp import greedy
from src.expansion.routing import load,sha,SPEEDS,THRESHOLDS,BUDGETS,VERSION
from src.expansion.optimise import solve,minimax,gain

def case_name(threshold,speed): return f't{threshold}_s{round(speed*100):03d}'

def input_signature(root,pop):
    from src.expansion import optimise
    spec=dict(speeds=SPEEDS,thresholds=THRESHOLDS,budgets=BUDGETS,version='expansion-2',
        study_code_sha256=sha(Path(__file__)),optimiser_code_sha256=sha(Path(optimise.__file__)))
    return hashlib.sha256((sha(Path(root)/'expansion/routing_v2.npz')+np.asarray(pop,float).tobytes().hex()+json.dumps(spec,sort_keys=True)).encode()).hexdigest()

def run(root,time_limit=180):
    root=Path(root); out=root/'expansion'; out.mkdir(exist_ok=True)
    d,s,f,road,connector,ds,ss=load(root); w=d['pop'].to_numpy(float)
    existing=np.flatnonzero(bools(s.is_existing)); free=np.flatnonzero(~bools(s.is_existing)&(ss<=1000))
    if len(free)<max(BUDGETS): raise ValueError('Too few eligible new sites')
    signature=input_signature(root,w)
    scenarios={}; qa=[]
    for speed in SPEEDS:
        times=road.astype(float)/(60*speed)+connector
        for threshold in THRESHOLDS:
            name=case_name(threshold,speed); base=(times[:,existing]<=threshold).any(axis=1)
            a=times[:,free]<=threshold
            scenarios[name]=dict(cover=a,weights=w*~base,base=base,threshold=threshold,speed=speed)
            qa.append(dict(scenario=name,threshold_min=threshold,speed_scale=speed,
                existing_covered_pop=float(w[base].sum()),existing_coverage=float(w[base].sum()/w.sum())))
    pd.DataFrame(qa).to_csv(out/'baseline_scenarios.csv',index=False)
    # Observational equivalence: don't treat matching outcomes as independent evidence.
    equivalences=[]
    names=list(scenarios)
    for i,a in enumerate(names):
        for b in names[i+1:]:
            if np.array_equal(scenarios[a]['base'],scenarios[b]['base']) and np.array_equal(scenarios[a]['cover'],scenarios[b]['cover']):
                equivalences.append([a,b])
    write_json(out/'scenario_design.json',dict(signature=signature,thresholds=THRESHOLDS,speeds=SPEEDS,budgets=BUDGETS,
        factors=3,combinations=27,equivalent_coverage_scenarios=equivalences,eligible_new_candidates=len(free),
        fixed_existing_clinics=len(existing),population=float(w.sum()),
        definitions=['Uniform road-time scaling only; off-network connectors remain at 5 km/h.',
            'Service thresholds are policy choices, not random states. No scenario probabilities assigned.',
            'Primary robust plans address three speeds at each fixed threshold.',
            'Joint nine-scenario plans are policy-and-speed stress tests, not an assertion of interchangeable targets.',
            'Regret is loss of additional covered people relative to each scenario-specific optimum, same budget.',
            'Candidates with segment snaps over 1 km excluded; no capacity, land or cost feasibility established.']))
    checkpoints=out/'checkpoints'; checkpoints.mkdir(exist_ok=True)
    def cached(key,fn):
        path=checkpoints/f'{key}.json'
        if path.exists():
            saved=json.loads(path.read_text())
            if saved.get('signature')==signature:
                print('Cached '+key,flush=True); return saved['result']
        result=fn(); write_json(path,dict(signature=signature,result=result)); return result
    plans={}; solutions={}; case_rows=[]
    for k in BUDGETS:
        solutions[k]={}
        for name,case in scenarios.items():
            print(f'Solving expansion k={k}, {name}',flush=True)
            ex=cached(f'k{k}_exact_{name}',lambda:solve(case['cover'],case['weights'],k,time_limit))
            gr=greedy(case['cover'],case['weights'],k)
            if ex['status']!='OPTIMAL':
                raise RuntimeError(f'{name}, k{k}: scenario optimum not certified. Increase time limit before minimax claims.')
            solutions[k][name]=ex
            for method,result in [('exact',ex),('greedy',gr)]:
                key=f'k{k}_{method}_{name}'
                plans[key]=dict(budget=k,method=method,design_scenario=name,
                    local_selected=result['selected'],site_ids=s.iloc[free[result['selected']]].site_id.tolist(),
                    solver_status=result['status'],runtime_s=result['runtime_s'])
            case_rows.append(dict(budget=k,scenario=name,threshold_min=case['threshold'],speed_scale=case['speed'],
                actual_covered_pop=float(w[case['base']].sum()),optimal_gain=ex['objective'],
                greedy_gain=gr['objective'],greedy_gap_pct=100*(ex['objective']-gr['objective'])/ex['objective'] if ex['objective'] else 0,
                status=ex['status'],runtime_s=ex['runtime_s']))
        groups={f'speed_t{t}':[n for n,c in scenarios.items() if c['threshold']==t] for t in THRESHOLDS}
        groups['joint_stress']=names
        for group,group_names in groups.items():
            print(f'Solving robust k={k}, {group}',flush=True)
            covers=[scenarios[n]['cover'] for n in group_names]; weights=[scenarios[n]['weights'] for n in group_names]
            opts=[solutions[k][n]['objective'] for n in group_names]
            hints=[solutions[k][n]['selected'] for n in group_names]
            rb=cached(f'k{k}_robust_{group}',lambda:minimax(covers,weights,opts,k,time_limit,hints))
            key=f'k{k}_robust_{group}'
            plans[key]=dict(budget=k,method='robust',design_scenario=group,local_selected=rb['selected'],
                site_ids=s.iloc[free[rb['selected']]].site_id.tolist(),solver_status=rb['status'],
                runtime_s=rb['runtime_s'],certificate=rb,robust_scenarios=group_names)
            if group!='joint_stress':
                ref_q=next(q for q,n in enumerate(group_names) if scenarios[n]['speed']==1)
                print(f'Checking best nominal-optimal tie-break k={k}, {group}',flush=True)
                tie=cached(f'k{k}_tiebreak_{group}',lambda:minimax(covers,weights,opts,k,time_limit,hints,{ref_q:opts[ref_q]}))
                plans[f'k{k}_tiebreak_{group}']=dict(budget=k,method='tiebreak',design_scenario=group,
                    local_selected=tie['selected'],site_ids=s.iloc[free[tie['selected']]].site_id.tolist(),
                    solver_status=tie['status'],runtime_s=tie['runtime_s'],certificate=tie,
                    robust_scenarios=group_names,nominal_optimality_constraint=group_names[ref_q])
    pd.DataFrame(case_rows).to_csv(out/'scenario_solutions.csv',index=False)
    evaluations=[]; breakdown=[]; poverty=d.rwi_tercile.eq(1).to_numpy()
    for key,plan in plans.items():
        for name,case in scenarios.items():
            hit=case['cover'][:,plan['local_selected']].any(axis=1); extra=hit&~case['base']; total=hit|case['base']
            added=float(w[extra].sum()); optimum=solutions[plan['budget']][name]['objective']
            regret=max(0.,optimum-added)
            if added>optimum+1e-3: raise AssertionError('Plan contradicts scenario optimum')
            evaluations.append(dict(plan=key,budget=plan['budget'],method=plan['method'],scenario=name,
                threshold_min=case['threshold'],speed_scale=case['speed'],additional_population=added,
                total_coverage=float(w[total].sum()/w.sum()),poorest_additional_population=float(w[extra&poverty].sum()),
                poorest_coverage=float(w[total&poverty].sum()/w[poverty].sum()),
                regret_people=regret,regret_pct_of_optimal_gain=100*regret/optimum if optimum else 0))
            for tehsil in d.tehsil.unique():
                m=d.tehsil.eq(tehsil).to_numpy()
                breakdown.append(dict(plan=key,scenario=name,tehsil=tehsil,
                    additional_population=float(w[m&extra].sum()),coverage=float(w[m&total].sum()/w[m].sum())))
    ev=pd.DataFrame(evaluations); ev.to_csv(out/'cross_evaluation.csv',index=False)
    pd.DataFrame(breakdown).to_csv(out/'tehsil_evaluation.csv',index=False)
    robust_rows=[]
    for k in BUDGETS:
        for t in THRESHOLDS:
            ref=f'k{k}_exact_{case_name(t,1)}'; rb=f'k{k}_robust_speed_t{t}'
            a=ev[(ev.plan==ref)&(ev.threshold_min==t)]; b=ev[(ev.plan==rb)&(ev.threshold_min==t)]
            base_ref=float(a[a.speed_scale==1].additional_population.iloc[0]); base_rb=float(b[b.speed_scale==1].additional_population.iloc[0])
            worst_ref=float(a.regret_people.max()); worst_rb=float(b.regret_people.max())
            tie_key=f'k{k}_tiebreak_speed_t{t}'
            tie_rows=ev[(ev.plan==tie_key)&(ev.threshold_min==t)]
            tie_worst=float(tie_rows.regret_people.max())
            tie_gain=float(tie_rows[tie_rows.speed_scale==1].additional_population.iloc[0])
            if not np.isclose(tie_gain,base_ref,rtol=0,atol=1e-3): raise AssertionError('Tie-break lost nominal optimality')
            if plans[rb]['solver_status']=='OPTIMAL' and worst_rb>worst_ref+1e-3: raise AssertionError('Robust plan worse than feasible reference')
            robust_rows.append(dict(budget=k,threshold_min=t,reference_worst_regret=worst_ref,robust_worst_regret=worst_rb,
                reduction_in_worst_regret=worst_ref-worst_rb,reference_gain=base_ref,robust_gain_at_reference_speed=base_rb,
                reference_cost_of_robustness=base_ref-base_rb,status=plans[rb]['solver_status']))
            robust_rows[-1].update(best_nominal_tiebreak_worst_regret=tie_worst,
                robust_reduction_vs_best_nominal_tiebreak=tie_worst-worst_rb,
                tiebreak_status=plans[tie_key]['solver_status'])
    pd.DataFrame(robust_rows).to_csv(out/'robust_speed_summary.csv',index=False)
    # Set similarity is descriptive; judge performance interchangeability via regret.
    stability=[]
    for k in BUDGETS:
        ref=set(plans[f'k{k}_exact_{case_name(20,1)}']['site_ids'])
        for name in names:
            chosen=set(plans[f'k{k}_exact_{name}']['site_ids'])
            cross=ev[(ev.plan==f'k{k}_exact_{case_name(20,1)}')&(ev.scenario==name)].iloc[0]
            stability.append(dict(budget=k,scenario=name,site_jaccard=len(ref&chosen)/len(ref|chosen),
                reference_plan_regret_people=cross.regret_people,interpretation='Different sets need not imply a meaningful performance difference'))
    pd.DataFrame(stability).to_csv(out/'stability.csv',index=False)
    write_json(out/'plans.json',dict(signature=signature,plans=plans))
    chosen_rows=[]
    for key,plan in plans.items():
        if plan['method'] in ['robust','tiebreak'] or plan['design_scenario']==case_name(20,1):
            for j in plan['local_selected']:
                row=s.iloc[free[j]]
                chosen_rows.append(dict(plan=key,budget=plan['budget'],site_id=int(row.site_id),
                    latitude=row.geometry.y,longitude=row.geometry.x,snap_m=float(ss[free[j]]),
                    status='MODEL CANDIDATE ONLY - land, entrance, operation and staffing unverified'))
    pd.DataFrame(chosen_rows).to_csv(out/'candidate_shortlist.csv',index=False)
    write_json(out/'study_status.json',dict(signature=signature,scenario_solves=len(case_rows),
        plans=len(plans),cross_evaluations=len(ev),all_scenario_optima_certified=True,
        all_robust_optima_certified=all(p['solver_status']=='OPTIMAL' for p in plans.values() if p['method'] in ['robust','tiebreak']),
        routing_version=VERSION,validation='exploratory_not_field_validated'))
    return plans
