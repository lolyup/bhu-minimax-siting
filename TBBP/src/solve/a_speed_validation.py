"""Prepare reproducible J2 sample pairs; score independently observed trip times."""
import numpy as np
import pandas as pd
from src.solve.a_runtime import parser,inputs,write_json

def run(root,observations=None):
    d,s,f,tt,actual,k,fixed=inputs(root)
    if observations is None:
        pairs=np.argwhere(np.isfinite(actual)); rng=np.random.default_rng(42)
        sample=pairs[rng.choice(len(pairs),min(20,len(pairs)),replace=False)]
        rows=[dict(pair_id=f'{d.iloc[i].cell_id}:{f.iloc[j].fac_id}',cell_id=d.iloc[i].cell_id,
            fac_id=f.iloc[j].fac_id,origin_lat=d.geometry.iloc[i].y,origin_lon=d.geometry.iloc[i].x,
            destination_lat=f.geometry.iloc[j].y,destination_lon=f.geometry.iloc[j].x,
            modelled_min=float(actual[i,j]),google_min='',observed_at='',source='') for i,j in sample]
        pd.DataFrame(rows).to_csv(root/'interim/speed_review_queue.csv',index=False)
        return rows
    df=pd.read_csv(observations)
    required={'pair_id','modelled_min','google_min','observed_at','source'}
    if not required<=set(df) or df.pair_id.duplicated().any(): raise ValueError('Invalid observation table')
    if not np.isfinite(df[['modelled_min','google_min']]).all().all() or (df.google_min<=0).any(): raise ValueError('Missing/invalid times')
    if df[['observed_at','source']].isna().any().any(): raise ValueError('Observation provenance missing')
    df['diff_min']=df.modelled_min-df.google_min
    df[['pair_id','modelled_min','google_min','diff_min']].to_csv(root/'processed/speed_validation.csv',index=False)
    write_json(root/'processed/speed_validation.meta.json',dict(n=len(df),mean_error_min=float(df.diff_min.mean()),
        mae_min=float(df.diff_min.abs().mean()),note='Observation protocol and trip mode must match the model'))
    return df

def main():
    from pathlib import Path
    p=parser(__doc__); p.add_argument('--observations',type=Path)
    a=p.parse_args(); run(a.root,a.observations)
if __name__=='__main__': main()
