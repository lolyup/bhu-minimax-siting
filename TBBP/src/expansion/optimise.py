"""Exact expansion and minimax absolute regret, with explicit solver certificates."""
import time
import numpy as np
from ortools.linear_solver import pywraplp
from src.solve.a_mclp import exact,greedy

def compress(cover,weights):
    a=np.asarray(cover,bool); w=np.asarray(weights,float)
    if a.ndim!=2 or w.shape!=(len(a),) or not np.isfinite(w).all() or (w<0).any(): raise ValueError('Invalid coverage/weights')
    keep=(w>0)&a.any(axis=1); a=a[keep]; w=w[keep]
    if not len(w): return np.zeros((0,cover.shape[1]),bool),np.array([],float)
    patterns,inverse=np.unique(a,axis=0,return_inverse=True)
    return patterns,np.bincount(inverse,weights=w,minlength=len(patterns))

def solve(cover,weights,k,time_limit=180):
    a,w=compress(cover,weights)
    return exact(a,w,k,time_limit_s=time_limit)

def gain(cover,weights,selected):
    return float(np.asarray(weights,float)[np.asarray(cover,bool)[:,selected].any(axis=1)].sum()) if selected else 0.

def minimax(covers,weights,optima,k,time_limit=180,hints=(),minimum_gains=None):
    if not covers or len(covers)!=len(weights) or len(optima)!=len(covers): raise ValueError('Scenario mismatch')
    n=covers[0].shape[1]
    if k<0 or k>n or any(a.shape[1]!=n for a in covers): raise ValueError('Invalid budget/candidates')
    if not np.isfinite(optima).all() or min(optima)<0: raise ValueError('Invalid optimum references')
    started=time.perf_counter(); solver=pywraplp.Solver.CreateSolver('SCIP')
    solver.SetTimeLimit(int(time_limit*1000)); solver.SetNumThreads(1)
    x=[solver.BoolVar(f'x{j}') for j in range(n)]; solver.Add(solver.Sum(x)==k)
    z=solver.NumVar(0,solver.infinity(),'maximum_regret')
    for q,(a,w,opt) in enumerate(zip(covers,weights,optima)):
        a,w=compress(a,w); terms=[]
        for i,row in enumerate(a):
            y=solver.BoolVar(f'y{q}_{i}')
            solver.Add(y<=solver.Sum(x[j] for j in np.flatnonzero(row)))
            terms.append(float(w[i])*y)
        solver.Add(z>=float(opt)-solver.Sum(terms))
        if minimum_gains is not None and q in minimum_gains:
            solver.Add(solver.Sum(terms)>=float(minimum_gains[q])-1e-5)
    solver.Minimize(z)
    if hints:
        best=min(hints,key=lambda h:max(float(o)-gain(a,w,h) for a,w,o in zip(covers,weights,optima)))
        solver.SetHint(x,[int(j in best) for j in range(n)])
    status=solver.Solve()
    if status not in (solver.OPTIMAL,solver.FEASIBLE): raise RuntimeError(f'No minimax solution: {status}')
    selected=[j for j in range(n) if x[j].solution_value()>.5]
    regrets=[max(0.,float(o)-gain(a,w,selected)) for a,w,o in zip(covers,weights,optima)]
    value=max(regrets); bound=max(0.,min(value,float(solver.Objective().BestBound())))
    return dict(selected=selected,maximum_regret=value,lower_bound=bound,
        status='OPTIMAL' if status==solver.OPTIMAL else 'FEASIBLE',
        regret_bound_gap=value-bound,regrets=regrets,runtime_s=time.perf_counter()-started)
