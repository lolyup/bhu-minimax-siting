import itertools
import numpy as np
import pytest
from src.solve.a_mclp import exact,greedy
from src.solve.a8_solve_greedy import comparison

def brute(a,w,k,fixed=()):
    free=[j for j in range(a.shape[1]) if j not in fixed]
    return max(float(w[a[:,list(fixed)+list(comb)].any(axis=1)].sum()) if fixed or comb else 0.
               for comb in itertools.combinations(free,k))

@pytest.mark.parametrize('seed',range(12))
def test_exact_matches_exhaustive_and_greedy_bound(seed):
    rng=np.random.default_rng(seed); a=rng.random((9,7))<.35; w=rng.random(9)*30
    fixed=[0] if seed%2 else []; k=seed%4
    optimum=brute(a,w,k,fixed); result=exact(a,w,k,fixed,10); g=greedy(a,w,k,fixed)
    assert result['status']=='OPTIMAL'
    assert result['objective']==pytest.approx(optimum)
    assert len(result['selected'])==k+len(fixed)
    assert set(fixed)<=set(result['selected'])
    assert g['objective']<=optimum+1e-7
    base=float(w[a[:,fixed].any(axis=1)].sum()) if fixed else 0
    assert g['objective']-base>=(1-1/np.e)*(optimum-base)-1e-7

def test_empty_zero_ties_unreachable():
    assert greedy(np.zeros((3,4),bool),[1,2,3],2)['selected']==[0,1]
    assert exact(np.zeros((3,0),bool),[1,2,3],0)['objective']==0
    assert exact(np.ones((2,3),bool),[0,0],2)['objective']==0

def test_invalid_inputs():
    for k in [-1,4,1.5]:
        with pytest.raises(ValueError): exact(np.ones((2,3)),[1,2],k)
    with pytest.raises(ValueError): greedy(np.ones((2,3)),[1,-2],1)
    with pytest.raises(ValueError): exact(np.ones((2,3)),[1,np.nan],1)

def test_overlap_counted_once():
    a=np.array([[1,1],[1,0],[0,1]],bool)
    assert exact(a,[100,20,30],2)['objective']==150

def test_unproven_result_has_intervals():
    r=comparison(60,80,85,100,'FEASIBLE')
    assert r['current_pct_of_achievable'] is None
    assert r['current_pct_of_achievable_interval']==pytest.approx([60,100*60/85])
    assert r['greedy_gap_pct_interval']==pytest.approx([100*5/85,20])
    with pytest.raises(ValueError): comparison(110,80,85,100,'FEASIBLE')
