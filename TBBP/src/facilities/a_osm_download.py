"""One bounded, cached Overpass extraction; does not modify OpenStreetMap."""
from pathlib import Path
import hashlib
import json
import requests
from src.solve.a_runtime import parser,write_json

def run(root,bbox,endpoint='https://overpass-api.de/api/interpreter'):
    south,west,north,east=bbox
    if not (-90<=south<north<=90 and -180<=west<east<=180): raise ValueError('Invalid bbox')
    if (north-south)*(east-west)>4: raise ValueError('Use a small corridor bounding box, at most 4 square degrees')
    box=','.join(map(str,bbox))
    query=f'[out:json][timeout:120];(nwr[amenity~"^(clinic|doctors|hospital)$"]({box});nwr[healthcare~"^(clinic|doctor|hospital)$"]({box}););out center tags;'
    target=root/'raw/person_a/osm_healthcare.json'; target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists(): return target
    response=requests.post(endpoint,data={'data':query},headers={'User-Agent':'RaiwindTransect/1.0 (noncommercial facility coverage research)'},timeout=150)
    response.raise_for_status(); data=response.json()
    if data.get('remark'): raise RuntimeError(f'Overpass returned incomplete result: {data["remark"]}')
    target.write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    write_json(target.with_suffix('.manifest.json'),dict(endpoint=endpoint,query=query,
        timestamp=data.get('osm3s',{}).get('timestamp_osm_base'),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        attribution='OpenStreetMap contributors',licence='ODbL 1.0',complete_inventory=False))
    return target

def main():
    p=parser(__doc__); p.add_argument('--bbox',nargs=4,type=float,required=True,metavar=('S','W','N','E'))
    p.add_argument('--endpoint',default='https://overpass-api.de/api/interpreter')
    a=p.parse_args(); print(run(a.root,a.bbox,a.endpoint))
if __name__=='__main__': main()
