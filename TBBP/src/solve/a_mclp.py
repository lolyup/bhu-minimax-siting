"""Weighted MCLP, fixed external facilities, exactly k movable internal sites."""
import time
import numpy as np

def validate(cover,weights,k,fixed):
    a=np.asarray(cover,dtype=bool); w=np.asarray(weights,dtype=float)
    if a.ndim!=2 or w.shape!=(a.shape[0],): raise ValueError('Shape mismatch')
    if not np.isfinite(w).all() or (w<0).any(): raise ValueError('Invalid weights')
    fixed=sorted(set(fixed))
    if any(i<0 or i>=a.shape[1] for i in fixed): raise ValueError('Invalid fixed site')
    if not isinstance(k,(int,np.integer)) or k<0 or k>a.shape[1]-len(fixed): raise ValueError('Invalid budget')
    return a,w,fixed

def greedy(cover,weights,k,fixed=()):
    a,w,fixed=validate(cover,weights,k,fixed); started=time.perf_counter(); selected=list(fixed)
    hit=a[:,selected].any(axis=1) if selected else np.zeros(len(w),bool)
    available=np.ones(a.shape[1],bool); available[selected]=False
    for _ in range(k):
        gains=a.T@(w*~hit); gains[~available]=-np.inf
        j=int(np.argmax(gains)); selected.append(j); available[j]=False; hit|=a[:,j]
    return dict(selected=sorted(selected),objective=float(w[hit].sum()),status='GREEDY',runtime_s=time.perf_counter()-started)

def exact(cover,weights,k,fixed=(),time_limit_s=600):
    from ortools.linear_solver import pywraplp
    a,w,fixed=validate(cover,weights,k,fixed)
    if not np.isfinite(time_limit_s) or time_limit_s<=0: raise ValueError('Invalid time limit')
    started=time.perf_counter(); solver=pywraplp.Solver.CreateSolver('SCIP')
    if solver is None: raise RuntimeError('OR-Tools SCIP backend unavailable')
    solver.SetTimeLimit(int(time_limit_s*1000)); solver.SetNumThreads(1)
    x=[solver.BoolVar(f'x_{j}') for j in range(a.shape[1])]
    y=[solver.BoolVar(f'y_{i}') for i in range(len(w))]
    for j in fixed: solver.Add(x[j]==1)
    solver.Add(solver.Sum(x)==k+len(fixed))
    for i in range(len(w)): solver.Add(y[i]<=solver.Sum(x[j] for j in np.flatnonzero(a[i])))
    solver.Maximize(solver.Sum(float(w[i])*y[i] for i in range(len(w))))
    hint=greedy(a,w,k,fixed); solver.SetHint(x,[int(j in hint['selected']) for j in range(a.shape[1])])
    status=solver.Solve()
    if status not in (solver.OPTIMAL,solver.FEASIBLE): raise RuntimeError(f'No feasible solution (status {status})')
    selected=[j for j in range(a.shape[1]) if x[j].solution_value()>.5]
    hit=a[:,selected].any(axis=1) if selected else np.zeros(len(w),bool)
    value=float(w[hit].sum()); bound=value if status==solver.OPTIMAL else max(value,float(solver.Objective().BestBound()))
    return dict(selected=selected,objective=value,upper_bound=bound,relative_bound_gap=(bound-value)/bound if bound else 0.,
        status='OPTIMAL' if status==solver.OPTIMAL else 'FEASIBLE',runtime_s=time.perf_counter()-started)
