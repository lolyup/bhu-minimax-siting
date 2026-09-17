"""B10: per-tehsil evaluation of one globally optimized corridor placement."""
import json
import numpy as np
import pandas as pd
from src.solve.a_runtime import parser,inputs,covered,bools,read_layer,problem_digest

def run(root,threshold=None):
    from src import config as C
    threshold=C.THRESHOLD_MIN if threshold is None else threshold
    d,s,f,tt,actual,k,fixed=inputs(root)
    result=json.loads((root/'processed/solution_exact.json').read_text())
    if result['threshold_min']!=threshold or result['problem_sha256']!=problem_digest(d,s,f,tt,actual):
        raise ValueError('Exact result is stale')
    a=covered(actual,list(range(len(f))),threshold); b=covered(tt,result['selected'],threshold)
    areas=read_layer(root,'study_area.gpkg','tehsils',['tehsil']).to_crs(C.CRS_METRIC)
    area_km2=dict(zip(areas.tehsil,areas.geometry.area/1e6)); rows=[]
    for name in list(areas.tehsil)+['ALL']:
        m=d.tehsil.eq(name).to_numpy() if name!='ALL' else np.ones(len(d),bool)
        pop=float(d.loc[m,'pop'].sum()); area=area_km2[name] if name!='ALL' else areas.union_all().area/1e6
        ca=float(d.loc[m&a,'pop'].sum()); cb=float(d.loc[m&b,'pop'].sum())
        rows.append(dict(tehsil=name,pop=pop,area_km2=area,density=pop/area if area else np.nan,
            n_facilities=int((f.tehsil.eq(name).to_numpy() & ~bools(f.in_buffer)).sum()) if name!='ALL' else k,
            covered_actual=ca,covered_best_feasible=cb,cov_actual=ca/pop if pop else 0,
            cov_optimal=cb/pop if pop else 0,gap_pts=100*(cb-ca)/pop if pop else 0,
            solver_status=result['status'],threshold_min=threshold))
    frame=pd.DataFrame(rows); frame.to_csv(root/'processed/results_by_tehsil.csv',index=False)
    return frame

def main():
    a=parser(__doc__).parse_args(); run(a.root,a.threshold_min)
if __name__=='__main__': main()
