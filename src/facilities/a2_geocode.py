"""A2: accept supplied coordinates or conservative exact-name OSM matches.

Ambiguous/nonmatches stay unresolved; no village centroids masquerade as clinics.
OSM GeoJSON point/centre coordinates are approximate until human review.
"""
import json
import numpy as np
import pandas as pd
from src.facilities.a1_get_list import norm
from src.solve.a_runtime import parser,write_json

def osm_rows(path):
    data=json.loads(path.read_text(encoding='utf-8')); rows=[]
    for e in data.get('elements',[]):
        tags=e.get('tags',{}); centre=e.get('center',e)
        if 'lat' not in centre or 'lon' not in centre: continue
        name=tags.get('name',tags.get('name:en',''))
        if name: rows.append(dict(name=name,lat=centre['lat'],lon=centre['lon'],
            external_id=f"{e['type']}/{e['id']}",district=tags.get('addr:district',''),
            category=tags.get('amenity',tags.get('healthcare',''))))
    return pd.DataFrame(rows,columns=['name','lat','lon','external_id','district','category'])

def geocode(df,lookup):
    df=df.copy()
    for col in ['lat','lon']:
        df[col]=pd.to_numeric(df[col],errors='coerce') if col in df else np.nan
    df['geocode_conf']='failed'; df['geocode_source']=''; df['geocode_candidates']=0
    for i,row in df.iterrows():
        if np.isfinite(row.lat) and np.isfinite(row.lon) and 30<=row.lat<=32.5 and 73<=row.lon<=75.5:
            df.loc[i,['geocode_conf','geocode_source']]=['medium','source_coordinates']; continue
        df.loc[i,['lat','lon']]=np.nan
        matches=lookup[lookup.name.map(norm)==norm(row['name'])] if len(lookup) else lookup
        if 'district' in matches:
            matches=matches[(matches.district=='') | (matches.district.map(norm)==norm(row.district))]
        df.loc[i,'geocode_candidates']=len(matches)
        if len(matches)==1:
            m=matches.iloc[0]
            if not (30<=float(m.lat)<=32.5 and 73<=float(m.lon)<=75.5): continue
            df.loc[i,['lat','lon','geocode_conf','geocode_source']]=[m.lat,m.lon,'medium','osm_exact_name']
    df['verified']=False
    return df

def run(root,lookup=None):
    df=pd.read_csv(root/'interim/bhu_list.csv',keep_default_na=False)
    points=osm_rows(lookup) if lookup and lookup.suffix=='.json' else pd.read_csv(lookup).fillna('') if lookup else pd.DataFrame(columns=['name','lat','lon'])
    out=geocode(df,points); out.to_csv(root/'interim/bhu_geocoded.csv',index=False)
    duplicate=out[out.geocode_conf.ne('failed') & out.duplicated(['lat','lon'],keep=False)]
    duplicate.to_csv(root/'interim/coordinate_duplicate_review.csv',index=False)
    write_json(root/'interim/geocoding_summary.json',dict(total=len(out),resolved=int(out.geocode_conf.ne('failed').sum()),
        unresolved=int(out.geocode_conf.eq('failed').sum()),human_verified=0,rows_sharing_coordinates=len(duplicate)))
    return out

def main():
    from pathlib import Path
    p=parser(__doc__); p.add_argument('--lookup',type=Path)
    a=p.parse_args(); run(a.root,a.lookup)
if __name__=='__main__': main()
