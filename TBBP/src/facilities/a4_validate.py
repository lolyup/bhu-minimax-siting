"""A4: reproducible human-review queue and strictly gated facility publication."""
import numpy as np
import pandas as pd
import geopandas as gpd
from src.solve.a_runtime import parser,read_layer,save_layer,write_json

def run(root,reviews=None,allow_unreviewed=False):
    path=root/'interim/bhu_matched.csv'
    if not path.exists(): path=root/'interim/bhu_geocoded.csv'
    f=pd.read_csv(path,keep_default_na=False)
    source_count=len(f)
    for col in ['lat','lon']: f[col]=pd.to_numeric(f[col],errors='coerce')
    queue=f.sample(n=min(25,len(f)),random_state=42)[['fac_id','name','address','lat','lon']].copy()
    for col in ['decision','reviewer','reviewed_at','evidence_url','notes']: queue[col]=''
    queue_path=root/'interim/facility_review_queue.csv'
    if queue_path.exists():
        old=pd.read_csv(queue_path,keep_default_na=False)
        if not set(old.fac_id)<=set(f.fac_id):
            if old.decision.ne('').any(): raise ValueError('Existing review queue belongs to another inventory; preserve it before proceeding')
            queue.to_csv(queue_path,index=False)
    if not queue_path.exists(): queue.to_csv(queue_path,index=False)
    f['verified']=False; rejected=set(); reviewed=set()
    if reviews:
        r=pd.read_csv(reviews,keep_default_na=False)
        required={'fac_id','decision','reviewer','reviewed_at','evidence_url'}
        if not required<=set(r) or r.fac_id.duplicated().any(): raise ValueError('Invalid human review file')
        if not set(r.fac_id)<=set(f.fac_id): raise ValueError('Unknown reviewed facility')
        if not r.decision.isin(['','accept','reject']).all(): raise ValueError('Review decision must be accept/reject/blank')
        for _,row in r.iterrows():
            if row.decision in ['accept','reject']:
                if not all(str(row[c]).strip() for c in ['reviewer','reviewed_at','evidence_url']): raise ValueError('Review needs human reviewer, date and evidence')
                reviewed.add(row.fac_id)
            if row.decision=='accept':
                if not all(str(row[c]).strip() for c in ['reviewer','reviewed_at','evidence_url']): raise ValueError('Acceptance needs human reviewer, date and evidence')
                f.loc[f.fac_id==row.fac_id,'verified']=True
                if 'corrected_lat' in row and str(row.corrected_lat).strip():
                    lat=float(row.corrected_lat); lon=float(row.corrected_lon)
                    if not (30<=lat<=32.5 and 73<=lon<=75.5): raise ValueError('Correction outside regional bounds')
                    f.loc[f.fac_id==row.fac_id,['lat','lon']]=[lat,lon]
            elif row.decision=='reject': rejected.add(row.fac_id)
    valid=np.isfinite(f.lat) & np.isfinite(f.lon) & f.lat.between(-90,90) & f.lon.between(-180,180)
    write_json(root/'interim/facility_validation_summary.json',dict(total=len(f),geocoded=int(valid.sum()),
        verified=int(f.verified.sum()),rejected=len(rejected),required_sample=min(25,len(f)),reviewed=len(reviewed),
        accepted_fraction=int(f.verified.sum())/len(reviewed) if reviewed else None))
    unresolved=~valid & ~f.fac_id.isin(rejected)
    duplicates=valid & f.duplicated(['lat','lon'],keep=False) & ~f.fac_id.isin(rejected)
    conflicts=duplicates & ~f.verified
    required_sample=set(pd.read_csv(queue_path).fac_id)
    if (unresolved.any() or conflicts.any() or not required_sample<=reviewed) and not allow_unreviewed:
        raise ValueError('Facility publication paused: resolve coordinates and complete human review; queue has been saved. --allow-unreviewed produces exploratory data only.')
    f=f[valid & ~f.fac_id.isin(rejected)].copy()
    if f.empty: raise ValueError('No usable facilities')
    g=gpd.GeoDataFrame(f,geometry=gpd.points_from_xy(f.lon,f.lat),crs=4326)
    area=read_layer(root,'study_area.gpkg','area',[]).union_all()
    buffer=read_layer(root,'study_area.gpkg','area_buffered',[]).union_all()
    g=g[g.geometry.map(buffer.covers)].copy(); g['in_buffer']=~g.geometry.map(area.covers)
    # B1 actually writes plural "tehsils" (shared prose has a singular typo).
    tehsils=read_layer(root,'study_area.gpkg','tehsils',['tehsil','district'])
    g['tehsil_match_count']=0
    for i,row in g.iterrows():
        hits=tehsils[tehsils.geometry.map(lambda p:p.covers(row.geometry))]
        g.loc[i,'tehsil_match_count']=len(hits)
        if len(hits)>1 and not allow_unreviewed: raise ValueError('Facility on overlapping tehsil polygons needs review')
        if len(hits): g.loc[i,['tehsil','district']]=hits.iloc[0][['tehsil','district']].to_list()
    g['validation_status']='exploratory' if allow_unreviewed else 'reviewed_sample'
    write_json(root/'processed/facilities.meta.json',dict(source_records=source_count,included=len(g),
        inside=int((~g.in_buffer).sum()),buffer=int(g.in_buffer.sum()),overlapping_tehsil_records=int((g.tehsil_match_count>1).sum()),
        mode='exploratory' if allow_unreviewed else 'reviewed_sample',
        tehsil_overlap_rule='First source polygon in same order as B5, exploratory only',
        warning='Unresolved source coordinates are excluded; collocated records retained pending review; operation and buffer completeness unverified'))
    save_layer(g,root/'processed/facilities.gpkg','facilities'); return g

def main():
    from pathlib import Path
    p=parser(__doc__); p.add_argument('--reviews',type=Path); p.add_argument('--allow-unreviewed',action='store_true')
    a=p.parse_args(); run(a.root,a.reviews,a.allow_unreviewed)
if __name__=='__main__': main()
