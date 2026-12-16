"""Readable single-panel figures for the paper, using existing plan results."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.expansion.routing import load
from src.solve.a_runtime import bools

def run(root):
    root=Path(root); out=root/'expansion/figures'; out.mkdir(exist_ok=True)
    ev=pd.read_csv(root/'expansion/cross_evaluation.csv')
    fig,ax=plt.subplots(figsize=(7,3.6))
    for key,label,color in [('k3_tiebreak_speed_t20','Best baseline-optimal tie','#b4542d'),('k3_robust_speed_t20','Minimum worst regret','#246b82')]:
        q=ev[(ev.plan==key)&(ev.threshold_min==20)].sort_values('speed_scale')
        ax.plot(q.speed_scale,q.additional_population/1000,'o-',color=color,label=label)
    ax.set(xlabel='Road speed multiplier',ylabel='Additional people covered (thousands)',xticks=[.75,1,1.25],ylim=(0,60))
    ax.grid(alpha=.15); ax.legend(); fig.tight_layout(); fig.savefig(out/'paper_tradeoff.png',dpi=220); plt.close(fig)
    d,s,f,road,conn,ds,ss=load(root); ex=bools(s.is_existing)
    plans=json.loads((root/'expansion/plans.json').read_text())['plans']
    chosen=plans['k3_robust_speed_t20']['site_ids']; ix=np.flatnonzero(s.site_id.isin(chosen))
    tt=road.astype(float)/60+conn; added=(tt[:,ix]<=20).any(axis=1)&~(tt[:,ex]<=20).any(axis=1)
    area=gpd.read_file(root/'processed/study_area.gpkg',layer='tehsils').to_crs(32643)
    fig,ax=plt.subplots(figsize=(7,4.6)); area.boundary.plot(ax=ax,color='#8e979d',linewidth=.7)
    f.to_crs(32643).plot(ax=ax,color='#c1c9cc',markersize=8,label='Existing clinic record')
    dd=d.loc[added].to_crs(32643); dd.plot(ax=ax,color='#dda743',markersize=np.maximum(6,np.sqrt(dd['pop'])*.6),alpha=.6,label='Newly covered demand')
    sm=s[s.site_id.isin(chosen)].to_crs(32643); sm.plot(ax=ax,color='#246b82',marker='x',markersize=70,label='Hypothetical new site')
    for row in sm.itertuples(): ax.annotate(str(row.site_id),(row.geometry.x,row.geometry.y),xytext=(5,5),textcoords='offset points',fontsize=9)
    for row in area.itertuples():
        p=row.geometry.representative_point(); ax.annotate(row.tehsil,(p.x,p.y),ha='center',fontsize=8,color='#555555')
    b=area.total_bounds; ax.set(xlim=(b[0]-1000,b[2]+1000),ylim=(b[1]-1000,b[3]+1000))
    ax.annotate('N',xy=(.96,.94),xytext=(.96,.84),xycoords='axes fraction',ha='center',arrowprops=dict(arrowstyle='->'))
    ax.set_axis_off(); ax.legend(loc='lower left',fontsize=8); fig.tight_layout(); fig.savefig(out/'paper_map.png',dpi=220); plt.close(fig)

if __name__=='__main__':
    from src import config as C
    run(C.ROOT)
