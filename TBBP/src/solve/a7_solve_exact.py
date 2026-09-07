"""A7: OR-Tools integer program with certified bound."""
import numpy as np
from src import config as C
from src.solve.a_runtime import parser,inputs,write_json,save_layer,problem_digest
from src.solve.a_mclp import exact

def run(root,threshold=C.THRESHOLD_MIN,time_limit=600):
    d,s,f,tt,actual,k,fixed=inputs(root)
    if not np.isfinite(threshold) or threshold<=0: raise ValueError('Threshold must be positive and finite')
    result=exact(tt<=threshold,d['pop'].to_numpy(),k,fixed,time_limit)
    result.update(threshold_min=threshold,budget=k,fixed_buffer_facilities=len(fixed),covered_pop=result['objective'],
        coverage=result['objective']/float(d['pop'].sum()),site_ids=s.iloc[result['selected']].site_id.tolist())
    chosen=s.iloc[result['selected']].copy(); chosen['objective']='population'
    result['problem_sha256']=problem_digest(d,s,f,tt,actual)
    save_layer(chosen,root/'processed/solution_exact.gpkg','solution'); write_json(root/'processed/solution_exact.json',result)
    return result

def main():
    p=parser(__doc__); p.add_argument('--time-limit-s',type=float,default=600)
    a=p.parse_args(); run(a.root,a.threshold_min,a.time_limit_s)
if __name__=='__main__': main()
