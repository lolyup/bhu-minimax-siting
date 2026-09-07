"""A3: independent name-and-distance validation; never train the inventory on places."""
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from src.facilities.a1_get_list import norm
from src.facilities.a2_geocode import osm_rows
from src.solve.a_runtime import parser,write_json

def crosscheck(facilities,reference,max_distance_m=500,min_name_score=.65):
    rows=[]
    valid=reference.dropna(subset=['lat','lon']).copy()
    if len(valid):
        ref=gpd.GeoDataFrame(valid,geometry=gpd.points_from_xy(valid.lon,valid.lat),crs=4326).to_crs(32643)
    for _,f in facilities.iterrows():
        result=dict(fac_id=f.fac_id,reference_id='',distance_m=None,name_score=None,match_status='unresolved_coordinates')
        if pd.notna(f.lat) and pd.notna(f.lon):
            result['match_status']='no_match'
            if len(valid):
                pt=gpd.GeoSeries(gpd.points_from_xy([f.lon],[f.lat]),crs=4326).to_crs(32643).iloc[0]
                distance=ref.distance(pt).to_numpy()
                choices=[]
                for j in np.flatnonzero(distance<=max_distance_m):
                    score=SequenceMatcher(None,norm(f['name']),norm(ref.iloc[j]['name'])).ratio()
                    if score>=min_name_score: choices.append((j,score))
                result['match_status']='ambiguous' if len(choices)>1 else 'matched' if choices else 'no_match'
                if choices:
                    j,score=sorted(choices,key=lambda z:(-z[1],distance[z[0]]))[0]
                    result.update(reference_id=str(ref.iloc[j].get('external_id',j)),distance_m=float(distance[j]),name_score=score)
        rows.append(result)
    return pd.DataFrame(rows)

def run(root,reference):
    f=pd.read_csv(root/'interim/bhu_geocoded.csv')
    r=osm_rows(reference) if reference.suffix=='.json' else pd.read_csv(reference)
    for col in ['lat','lon']: r[col]=pd.to_numeric(r[col],errors='coerce')
    matches=crosscheck(f,r); matches.to_csv(root/'interim/bhu_crosscheck.csv',index=False)
    f.merge(matches,on='fac_id',validate='one_to_one').to_csv(root/'interim/bhu_matched.csv',index=False)
    independent=not (reference.suffix=='.json' and f.get('geocode_source',pd.Series(dtype=str)).eq('osm_exact_name').any())
    write_json(root/'interim/crosscheck_summary.json',dict(reference=reference.name,independent=independent,
        statuses=matches.match_status.value_counts().to_dict(),note='OSM geocoding and OSM crosscheck share a source. Places data remains validation-only.'))
    return matches

def main():
    p=parser(__doc__); p.add_argument('--reference',required=True,type=Path)
    a=p.parse_args(); run(a.root,a.reference)
if __name__=='__main__': main()
