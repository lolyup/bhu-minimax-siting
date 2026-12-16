"""B9: re-solve sensitivity cases without overwriting baseline outputs."""
import json
import numpy as np
import pandas as pd
from src import config as C
from src.solve.a_runtime import parser,inputs,covered,problem_digest,write_json
from src.solve.a_mclp import exact,greedy

def run(root,threshold=None,time_limit=120):
    threshold=C.THRESHOLD_MIN if threshold is None else threshold
    d,s,f,tt,actual,k,fixed=inputs(root); population=d['pop'].to_numpy(float)
    base=json.loads((root/'processed/solution_exact.json').read_text())
    if base['problem_sha256']!=problem_digest(d,s,f,tt,actual) or base['threshold_min']!=threshold:
        raise ValueError('Baseline result is stale')
    base_actual=float(population[covered(actual,list(range(len(f))),threshold)].sum())/population.sum()
    base_gap=100*(base['objective']/population.sum()-base_actual)
    scenarios={'baseline':{},**C.SENSITIVITY,'threshold_30':{'threshold_min':30},
               'fast_roads':{'speed_scale':1.25},'longer_snap_connectors':{'connector_extra_min':5}}
    rows=[]; details={}
    for name,case in scenarios.items():
        weights=population*case.get('pop_scale',1)
        cutoff=float(case.get('threshold_min',threshold)); speed=float(case.get('speed_scale',1))
        extra=float(case.get('connector_extra_min',0))
        # Conservative total-time scaling. Connector time also scales; record this explicitly.
        model=tt/speed+extra; observed=actual/speed+extra
        ca=float(weights[covered(observed,list(range(len(f))),cutoff)].sum())
        if name=='baseline': result=base
        elif set(case)=={'pop_scale'}:
            scale=case['pop_scale']; result={**base,'objective':base['objective']*scale,'upper_bound':base['upper_bound']*scale}
        else:
            result=exact(model<=cutoff,weights,k,fixed,time_limit)
        feasible=result['objective']; upper=result['upper_bound']; total=float(weights.sum())
        gap=100*(feasible-ca)/total
        rows.append(dict(case=name,cov_actual=ca/total,cov_optimal=feasible/total,gap_pts=gap,
            delta_vs_base=gap-base_gap,solver_status=result['status'],upper_coverage=upper/total,
            current_pct_lower=100*ca/upper if upper else np.nan,
            current_pct_upper=100*ca/feasible if feasible else np.nan,threshold_min=cutoff,
            time_scale=1/speed,pop_scale=case.get('pop_scale',1)))
        details[name]=result
        print(f'Sensitivity {name}: actual={ca/total:.3%}, best={feasible/total:.3%}, {result["status"]}',flush=True)
    frame=pd.DataFrame(rows); frame.to_csv(root/'processed/sensitivity.csv',index=False)
    write_json(root/'processed/sensitivity_solutions.json',details)
    write_json(root/'processed/sensitivity.meta.json',dict(problem_sha256=problem_digest(d,s,f,tt,actual),
        baseline_threshold_min=threshold,time_limit_s=time_limit,
        caveats=['Uniform population scaling leaves percentage coverage and siting optimum unchanged; it is not a spatial uncertainty test.',
                 'Speed scenarios conservatively scale total route time, including snap connectors.',
                 'Reported best-feasible gaps are not certified optimal gaps when status is FEASIBLE.']))
    return frame

def main():
    p=parser(__doc__); p.add_argument('--time-limit-s',type=float,default=120)
    a=p.parse_args(); run(a.root,a.threshold_min,a.time_limit_s)
if __name__=='__main__': main()
