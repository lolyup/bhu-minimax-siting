"""Verify all saved plan scores and replay exact/minimax analysis in a fresh directory."""
from pathlib import Path
import json,sys,platform,tempfile,shutil
from importlib.metadata import version
import numpy as np
import pandas as pd
from src.expansion.routing import load,sha,SPEEDS,THRESHOLDS
from src.expansion.optimise import solve,minimax
from src.solve.a_runtime import bools,write_json

def run(root,replay=True):
    root=Path(root); out=root/'expansion'
    d,s,f,road,connector,ds,ss=load(root); pop=d['pop'].to_numpy(float)
    existing=np.flatnonzero(bools(s.is_existing)); free=np.flatnonzero(~bools(s.is_existing)&(ss<=1000))
    saved=json.loads((out/'plans.json').read_text()); plans=saved['plans']
    ev=pd.read_csv(out/'cross_evaluation.csv'); cases=pd.read_csv(out/'scenario_solutions.csv')
    design=json.loads((out/'scenario_design.json').read_text())
    if saved['signature']!=design['signature']: raise AssertionError('Signature mismatch')
    from src.expansion.study import input_signature
    if saved['signature']!=input_signature(root,pop): raise AssertionError('Inputs or solver code changed')
    masks={}
    for threshold in THRESHOLDS:
        for speed in SPEEDS:
            times=road.astype(float)/(60*speed)+connector
            masks[(threshold,speed)]=(times[:,existing]<=threshold).any(axis=1),times[:,free]<=threshold
    for key,plan in plans.items():
        ids=plan['local_selected']
        if len(ids)!=plan['budget'] or len(set(ids))!=len(ids) or min(ids)<0 or max(ids)>=len(free): raise AssertionError('Invalid selected set')
        if s.iloc[free[ids]].site_id.tolist()!=plan['site_ids']: raise AssertionError('Site mapping mismatch')
        rows=ev[ev.plan==key]
        if len(rows)!=9: raise AssertionError('Incomplete cross evaluation')
        for row in rows.itertuples():
            base,a=masks[(row.threshold_min,row.speed_scale)]
            gain=float(pop[a[:,ids].any(axis=1)&~base].sum())
            if not np.isclose(gain,row.additional_population,rtol=0,atol=1e-4): raise AssertionError('Saved coverage differs')
        if plan['method'] in ['robust','tiebreak']:
            measured=rows[rows.scenario.isin(plan['robust_scenarios'])].regret_people.max()
            if not np.isclose(measured,plan['certificate']['maximum_regret'],rtol=0,atol=1e-3): raise AssertionError('Regret certificate differs')
            if plan['method']=='tiebreak':
                if rows[rows.scenario==plan['nominal_optimality_constraint']].regret_people.max()>1e-3: raise AssertionError('Tie-break not nominal optimal')
    for t in THRESHOLDS:
        for low,high in zip(SPEEDS[:-1],SPEEDS[1:]):
            a,b=masks[(t,low)],masks[(t,high)]
            if (a[0]&~b[0]).any() or (a[1]&~b[1]).any(): raise AssertionError('Speed monotonicity violated')
    for speed in SPEEDS:
        for low,high in zip(THRESHOLDS[:-1],THRESHOLDS[1:]):
            a,b=masks[(low,speed)],masks[(high,speed)]
            if (a[0]&~b[0]).any() or (a[1]&~b[1]).any(): raise AssertionError('Threshold monotonicity violated')
    proof=dict(plan_scores_checked=len(plans),cross_evaluations_checked=len(ev),
        checks='Passed: budgets, site IDs, all plan coverage scores, minimax certificates and speed/threshold monotonicity',
        signature=saved['signature'],fresh_directory_replay='not_run',
        environment=dict(python=sys.version,platform=platform.platform(),packages={n:version(n) for n in ['numpy','pandas','geopandas','shapely','scipy','ortools','networkx']}),
        limitations='Frozen-input analytical replay, not independent-machine, source-data or field validation')
    if replay:
        with tempfile.TemporaryDirectory(prefix='tbbp-expansion-replay-') as temp:
            clean=Path(temp); (clean/'processed').mkdir(); (clean/'expansion').mkdir()
            for name in ['demand.gpkg','facilities.gpkg','candidates.gpkg']:
                shutil.copy2(root/'processed'/name,clean/'processed'/name)
            shutil.copy2(out/'routing_v2.npz',clean/'expansion/routing_v2.npz')
            rd,rs,rf,rr,rc,rds,rss=load(clean); rw=rd['pop'].to_numpy(float)
            rex=np.flatnonzero(bools(rs.is_existing)); rfree=np.flatnonzero(~bools(rs.is_existing)&(rss<=1000))
            covers=[]; weights=[]; opts=[]; hints=[]
            for speed in SPEEDS:
                tt=rr.astype(float)/(60*speed)+rc; base=(tt[:,rex]<=20).any(axis=1)
                a=tt[:,rfree]<=20; w=rw*~base; result=solve(a,w,3,180)
                old=cases[(cases.budget==3)&(cases.threshold_min==20)&(cases.speed_scale==speed)].iloc[0]
                if result['status']!='OPTIMAL' or not np.isclose(result['objective'],old.optimal_gain,rtol=0,atol=1e-3): raise AssertionError('Exact replay not certified/mismatch')
                covers.append(a); weights.append(w); opts.append(result['objective']); hints.append(result['selected'])
            robust=minimax(covers,weights,opts,3,180,hints)
            old=plans['k3_robust_speed_t20']['certificate']
            if robust['status']!='OPTIMAL' or not np.isclose(robust['maximum_regret'],old['maximum_regret'],rtol=0,atol=1e-3): raise AssertionError('Minimax replay mismatch')
            proof['fresh_directory_replay']=dict(status='passed',case='budget 3, threshold 20, all three speeds',
                exact_optima=opts,minimax_maximum_regret=robust['maximum_regret'])
    paths=[root/'processed'/n for n in ['demand.gpkg','facilities.gpkg','candidates.gpkg','study_area.gpkg']]
    paths+=list((root/'src/expansion').glob('*.py'))
    paths+=[p for p in out.rglob('*') if p.is_file() and p.name!='verification.json' and '__pycache__' not in p.parts]
    proof['files']={str(p.relative_to(root)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in paths}
    write_json(out/'verification.json',proof); return proof
