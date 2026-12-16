"""Resolve review bookkeeping questions from frozen inputs, without new scenarios."""
from pathlib import Path
import json
import numpy as np
from src.expansion.routing import load
from src.solve.a_runtime import bools,write_json

def run(root):
    root=Path(root); d,s,f,road,connector,ds,ss=load(root)
    pop=d['pop'].to_numpy(float); ex=bools(s.is_existing)
    near=(road[:,ex].astype(float)/60+connector[:,ex]).min(axis=1)
    rejected=ds>1000; infinite=~np.isfinite(near)
    assert not (rejected & ~infinite).any()
    groups={'attachment_rejected':rejected,'attached_no_finite_route':~rejected&infinite,
            'finite_route_over_20':np.isfinite(near)&(near>20),'covered':near<=20}
    assert np.all(sum(mask.astype(int) for mask in groups.values())==1)
    lower=d.rwi_tercile.eq(1).to_numpy()
    result=dict(noncoverage={k:dict(cells=int(m.sum()),population=float(pop[m].sum())) for k,m in groups.items()},
        rejected_is_subset_of_no_finite_route=True,no_finite_route_population=float(pop[infinite].sum()),
        sites=dict(total=len(s),existing=int(ex.sum()),existing_attached=int((ex&(ss<=1000)).sum()),
            new_total=int((~ex).sum()),new_attached=int((~ex&(ss<=1000)).sum()),
            all_attached=int((ss<=1000).sum()),existing_rejected=s.loc[ex&(ss>1000),['site_id','fac_id']].to_dict('records')),
        wealth=dict(lower_group_population=float(pop[lower].sum()),lower_group_cells=int(lower.sum()),
            lower_group_population_share=float(pop[lower].sum()/pop.sum()),
            missing_rwi=int(d.rwi.isna().sum()) if 'rwi' in d else None,
            missing_tercile=int(d.rwi_tercile.isna().sum()),
            definition='Nearest RWI point; local retained-cell count quantiles, not population weighted; equal values kept together.'),
        warning='Diagnostic categories describe this model, not independently confirmed causes of isolation.')
    plans=json.loads((root/'expansion/plans.json').read_text())['plans']
    result['solver_bound_gaps']={k:p['certificate']['regret_bound_gap'] for k,p in plans.items() if 'certificate' in p}
    p=plans['k1_exact_t15_s075']; ids=[int(np.flatnonzero(s.site_id.to_numpy()==v)[0]) for v in p['site_ids']]
    tt=road.astype(float)/(60*.75)+connector; base=(tt[:,ex]<=15).any(axis=1)
    added=(tt[:,ids]<=15).any(axis=1)&~base
    result['large_gain_case']=dict(site_ids=p['site_ids'],cells=int(added.sum()),population=float(pop[added].sum()),
        by_tehsil={str(t):float(pop[added&d.tehsil.eq(t).to_numpy()].sum()) for t in d.tehsil.unique()},
        interpretation='Geographic threshold crossing only; unlimited capacity, not patients served.')
    write_json(root/'expansion/publication_audit.json',result)
    return result

if __name__=='__main__':
    from src import config as C
    print(json.dumps(run(C.ROOT),indent=2))
