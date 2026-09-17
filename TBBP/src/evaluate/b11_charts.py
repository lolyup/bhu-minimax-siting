"""B11: actual vs global-placement coverage and sensitivity intervals."""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.solve.a_runtime import parser

def run(root):
    table=pd.read_csv(root/'processed/results_by_tehsil.csv'); table=table[table.tehsil!='ALL']
    sensitivity=pd.read_csv(root/'processed/sensitivity.csv'); dest=root/'figures'; dest.mkdir(exist_ok=True)
    fig,ax=plt.subplots(figsize=(10,5)); x=np.arange(len(table)); w=.38
    ax.bar(x-w/2,100*table.cov_actual,w,label='Existing clinics',color='#c25b2c')
    ax.bar(x+w/2,100*table.cov_optimal,w,label='Best corridor placement',color='#287e8d')
    ax.set(xticks=x,xticklabels=table.tehsil,ylabel='Retained population covered (%)',ylim=(0,105),title='Coverage by tehsil')
    ax.legend(); ax.tick_params(axis='x',rotation=15); fig.tight_layout()
    fig.savefig(dest/'b11_coverage.png',dpi=160); fig.savefig(dest/'b11_coverage.svg'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,6)); y=np.arange(len(sensitivity))
    low=sensitivity.current_pct_lower.to_numpy(); high=sensitivity.current_pct_upper.to_numpy()
    ax.hlines(y,low,high,color='#287e8d',linewidth=4); ax.scatter((low+high)/2,y,color='#287e8d')
    ax.set(yticks=y,yticklabels=sensitivity['case'],xlabel='Current coverage as % of achievable coverage',title='Sensitivity: certified bounds where needed',xlim=(0,102))
    ax.grid(axis='x',alpha=.2); fig.tight_layout()
    fig.savefig(dest/'b11_sensitivity.png',dpi=160); fig.savefig(dest/'b11_sensitivity.svg'); plt.close(fig)
    return dest

def main():
    a=parser(__doc__).parse_args(); run(a.root)
if __name__=='__main__': main()
