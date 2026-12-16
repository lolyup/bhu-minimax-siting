"""Acquire public source inputs with caching and provenance for a clean rebuild."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
import hashlib
import json
import zipfile
import requests
from shapely.geometry import LineString,mapping
from shapely.ops import polygonize,unary_union
from src import config as C

def download(url,path):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        print('Downloading '+path.name,flush=True)
        with requests.get(url,stream=True,timeout=(30,180)) as r:
            r.raise_for_status()
            temp=path.with_suffix(path.suffix+'.part')
            with temp.open('wb') as f:
                for chunk in r.iter_content(1024*1024): f.write(chunk)
            temp.replace(path)
    return dict(file=str(path.relative_to(C.ROOT)),url=url,bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def relation(name,ident):
    dest=C.RAW/'osm_tehsils'/f'{name}.geojson'
    if dest.exists(): return dict(file=str(dest.relative_to(C.ROOT)),osm_relation=ident,cached=True)
    endpoint=f'https://api.openstreetmap.org/api/0.6/relation/{ident}/full.json'
    response=requests.get(endpoint,headers={'User-Agent':'RaiwindTransect/1.0 (academic research)'},timeout=180)
    response.raise_for_status(); data=response.json()
    if data.get('remark'): raise RuntimeError(data['remark'])
    rel=next(e for e in data['elements'] if e['type']=='relation' and e['id']==ident)
    nodes={e['id']:(e['lon'],e['lat']) for e in data['elements'] if e['type']=='node'}
    ways={e['id']:e for e in data['elements'] if e['type']=='way'}
    rings={role:[] for role in ['outer','inner']}
    for m in rel['members']:
        if m.get('role') in rings and m['type']=='way':
            rings[m['role']].append(LineString([nodes[n] for n in ways[m['ref']]['nodes']]))
    outer=unary_union(list(polygonize(unary_union(rings['outer']))))
    inner=unary_union(list(polygonize(unary_union(rings['inner'])))) if rings['inner'] else None
    shape=outer.difference(inner) if inner is not None else outer
    if shape.is_empty or not shape.is_valid: raise ValueError('Invalid OSM boundary')
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(dict(type='FeatureCollection',features=[dict(type='Feature',properties=rel['tags'],geometry=mapping(shape))])),encoding='utf-8')
    raw=C.RAW/f'osm_relation_{ident}.json'; raw.write_text(json.dumps(data),encoding='utf-8')
    return dict(file=str(dest.relative_to(C.ROOT)),osm_relation=ident,url=endpoint,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())

def main():
    sources=[
      ('https://data.worldpop.org/GIS/Population/Global_2000_2020_Constrained/2020/BSGM/PAK/pak_ppp_2020_UNadj_constrained.tif',C.RAW/'pak_ppp_2020_UNadj_constrained.tif'),
      ('https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N30E072_Map.tif',C.RAW/'ESA_WorldCover_10m_2021_v200_N30E072_Map.tif')]
    for package,needle,dest in [('cod-ab-pak','pak_admin_boundaries.geojson.zip','pak_boundaries.geojson.zip'),
                                 ('relative-wealth-index','ind_pak_relative_wealth_index.csv','ind_pak_relative_wealth_index.csv')]:
        r=requests.get('https://data.humdata.org/api/3/action/package_show',params={'id':package},timeout=60); r.raise_for_status()
        resources=r.json()['result']['resources']
        matches=[x for x in resources if needle in x['url']]
        if not matches: raise ValueError(f'Cannot locate {needle} in source metadata')
        sources.append((matches[0]['url'],C.RAW/dest))
    with ThreadPoolExecutor(max_workers=3) as pool: records=list(pool.map(lambda x:download(*x),sources))
    with zipfile.ZipFile(C.RAW/'pak_boundaries.geojson.zip') as z:
        names=[n for n in z.namelist() if Path(n).name=='pak_admin3.geojson']
        if len(names)!=1: raise ValueError(f'Unexpected boundary archive: {z.namelist()}')
        if not (C.RAW/'pak_admin3.geojson').exists(): (C.RAW/'pak_admin3.geojson').write_bytes(z.read(names[0]))
        if not (C.RAW/'pak_admin0.geojson').exists(): (C.RAW/'pak_admin0.geojson').write_bytes(z.read('pak_admin0.geojson'))
    for name,ident in [('model_town',16320536),('raiwind',16320538)]: records.append(relation(name,ident))
    (C.RAW/'terrain_sources.json').write_text(json.dumps(dict(retrieved_at=datetime.now(timezone.utc).isoformat(),sources=records),indent=2),encoding='utf-8')
    print('All terrain source inputs available.',flush=True)

if __name__=='__main__': main()
