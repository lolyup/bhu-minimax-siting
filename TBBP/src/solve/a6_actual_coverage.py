"""A6: population-weighted actual coverage including fixed buffer facilities."""
import pandas as pd
import numpy as np
from src import config as C
from src.solve.a_runtime import parser,inputs,covered,bools,write_json

def run(root,threshold=C.THRESHOLD_MIN):
    d,s,f,tt,actual,k,fixed=inputs(root); hit=covered(actual,list(range(len(f))),threshold); rows=[]
    for name in list(d.tehsil.unique())+['ALL']:
        mask=d.tehsil.eq(name).to_numpy() if name!='ALL' else np.ones(len(d),bool)
        pop=float(d.loc[mask,'pop'].sum()); reached=float(d.loc[mask & hit,'pop'].sum())
        n=int((f.tehsil.eq(name).to_numpy() & ~bools(f.in_buffer)).sum()) if name!='ALL' else k
        rows.append(dict(tehsil=name,pop=pop,n_facilities=n,covered_pop=reached,coverage=reached/pop if pop else 0.))
    pd.DataFrame(rows).to_csv(root/'processed/coverage_actual.csv',index=False)
    write_json(root/'processed/coverage_actual.meta.json',dict(threshold_min=threshold,budget=k,
        fixed_buffer_facilities=len(fixed),population_denominator='retained demand cells'))
    return rows

def main():
    a=parser(__doc__).parse_args(); run(a.root,a.threshold_min)
if __name__=='__main__': main()
