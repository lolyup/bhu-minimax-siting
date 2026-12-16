"""B8: descriptive objective fit; never infer policymakers' intentions."""
import json
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from src.solve.a_runtime import parser,inputs,covered,bools,problem_digest,write_json

def jaccard(a,b,weights=None):
    weights=np.ones(len(a)) if weights is None else np.asarray(weights,float)
    denominator=float(weights[a|b].sum())
    return float(weights[a&b].sum())/denominator if denominator else 1.

def run(root,threshold=None):
    from src import config as C
    threshold=C.THRESHOLD_MIN if threshold is None else threshold
    d,s,f,tt,actual,k,fixed=inputs(root)
    results=json.loads((root/'processed/solutions_by_objective.json').read_text())
    observed=covered(actual,list(range(len(f))),threshold)
    fm=f.loc[~bools(f.in_buffer)].to_crs(C.CRS_METRIC)
    coords=np.column_stack([fm.geometry.x,fm.geometry.y]); rows=[]
    for name,result in results.items():
        if result['status']=='UNAVAILABLE': continue
        if result['threshold_min']!=threshold: raise ValueError('Objective threshold mismatch')
        idx=[i for i in result['selected'] if i not in fixed]
        chosen=s.iloc[idx].to_crs(C.CRS_METRIC)
        dist=cKDTree(np.column_stack([chosen.geometry.x,chosen.geometry.y])).query(coords)[0] if len(chosen) and len(coords) else []
        hit=covered(tt,result['selected'],threshold)
        rows.append(dict(objective=name,mean_dist_m=float(np.mean(dist)) if len(dist) else np.nan,
            jaccard=jaccard(observed,hit),population_weighted_jaccard=jaccard(observed,hit,d['pop'].to_numpy()),
            solver_status=result['status']))
    frame=pd.DataFrame(rows)
    frame['distance_rank']=frame.mean_dist_m.rank(method='min')
    frame['coverage_rank']=frame.jaccard.rank(ascending=False,method='min')
    frame['rank']=(frame.distance_rank+frame.coverage_rank).rank(method='min')
    frame.to_csv(root/'processed/objective_fit.csv',index=False)
    write_json(root/'processed/objective_fit.meta.json',dict(threshold_min=threshold,
        rank_rule='Equal sum of distance and unweighted coverage-overlap ranks; ties retained',
        limitation='Descriptive resemblance only. Buffer clinics excluded from distance; included in coverage.'))
    return frame

def main():
    a=parser(__doc__).parse_args(); run(a.root,a.threshold_min)
if __name__=='__main__': main()
