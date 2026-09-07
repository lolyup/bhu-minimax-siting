"""A8: greedy comparison; report intervals when the MIP optimum is unproven."""
import json
import numpy as np
from src import config as C
from src.solve.a_runtime import parser,inputs,covered,write_json,save_layer,problem_digest
from src.solve.a_mclp import greedy

def comparison(actual,greedy_value,incumbent,upper,status):
    lower=max(actual,greedy_value,incumbent)
    if upper+1e-6<lower: raise ValueError('Solver bound contradicts feasible placement')
    upper=max(upper,lower)
    return dict(actual_covered_pop=actual,greedy_covered_pop=greedy_value,best_feasible_covered_pop=lower,optimal_upper_bound=upper,
        current_pct_of_achievable=100*actual/incumbent if status=='OPTIMAL' and incumbent else None,
        current_pct_of_achievable_interval=[100*actual/upper,100*actual/lower] if lower else None,
        greedy_approximation_gap_pct=100*(incumbent-greedy_value)/incumbent if status=='OPTIMAL' and incumbent else None,
        greedy_gap_pct_interval=[100*(lower-greedy_value)/lower,100*(upper-greedy_value)/upper] if upper else [0,0],solver_status=status)

def run(root,threshold=C.THRESHOLD_MIN):
    if not np.isfinite(threshold) or threshold<=0: raise ValueError('Invalid threshold')
    d,s,f,tt,actual,k,fixed=inputs(root); result=greedy(tt<=threshold,d['pop'].to_numpy(),k,fixed)
    result.update(threshold_min=threshold,site_ids=s.iloc[result['selected']].site_id.tolist())
    save_layer(s.iloc[result['selected']],root/'processed/solution_greedy.gpkg','solution')
    write_json(root/'processed/solution_greedy.json',result)
    ex=json.loads((root/'processed/solution_exact.json').read_text())
    if ex['threshold_min']!=threshold: raise ValueError('Exact and greedy thresholds differ')
    signature=problem_digest(d,s,f,tt,actual)
    if ex.get('problem_sha256')!=signature: raise ValueError('Inputs changed since exact solve; rerun A7')
    observed=float(d.loc[covered(actual,list(range(len(f))),threshold),'pop'].sum())
    summary=comparison(observed,result['objective'],ex['objective'],ex['upper_bound'],ex['status'])
    summary.update(threshold_min=threshold,total_population=float(d['pop'].sum()),budget=k,fixed_buffer_facilities=len(fixed))
    summary['problem_sha256']=signature
    write_json(root/'processed/comparison.json',summary); return summary

def main():
    a=parser(__doc__).parse_args(); run(a.root,a.threshold_min)
if __name__=='__main__': main()
