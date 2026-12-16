from itertools import combinations
import numpy as np
import pytest
from src.expansion.optimise import compress,solve,minimax,gain

def test_minimax_against_exhaustive_and_reference():
    rng=np.random.default_rng(2026)
    covers=[rng.random((8,6))<.35 for _ in range(3)]
    weights=[np.arange(1,9,dtype=float) for _ in covers]; k=2
    opts=[max(gain(a,w,list(c)) for c in combinations(range(6),k)) for a,w in zip(covers,weights)]
    expected=min(max(o-gain(a,w,list(c)) for a,w,o in zip(covers,weights,opts)) for c in combinations(range(6),k))
    result=minimax(covers,weights,opts,k,10)
    assert result['status']=='OPTIMAL'
    assert result['maximum_regret']==pytest.approx(expected)
    assert len(result['selected'])==k

def test_compression_preserves_objectives():
    a=np.array([[1,0],[1,0],[0,1],[0,0]],bool); w=np.array([3.,7.,4.,100.])
    b,v=compress(a,w)
    for selected in [[0],[1],[0,1]]: assert gain(a,w,selected)==gain(b,v,selected)
    assert solve(a,w,1,10)['objective']==10

def test_no_uncovered_population():
    a=np.ones((3,4),bool); w=np.zeros(3)
    assert solve(a,w,2,10)['objective']==0
    rb=minimax([a,a],[w,w],[0,0],2,10)
    assert rb['maximum_regret']==0 and len(rb['selected'])==2

def test_robust_can_trade_reference_gain_for_lower_worst_loss():
    # Site 0: (100,0); site 1: (0,100); site 2: (60,60).
    a=np.array([[1,0,0],[0,1,0],[0,0,1]],bool)
    w1=np.array([100,0,60]); w2=np.array([0,100,60])
    rb=minimax([a,a],[w1,w2],[100,100],1,10)
    assert rb['selected']==[2] and rb['maximum_regret']==40
    tie=minimax([a,a],[w1,w2],[100,100],1,10,minimum_gains={0:100})
    assert tie['selected']==[0] and tie['maximum_regret']==100
