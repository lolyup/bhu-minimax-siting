"""Download public BHU directory records using the site's own paginated endpoint."""
import hashlib
import json
import time
from datetime import datetime,timezone
import pandas as pd
import requests
from src.solve.a_runtime import parser,write_json
from src.facilities.a1_get_list import run as import_list

ENDPOINT='https://pshealthpunjab.gov.pk/Home/BHUHospital/'
PAGE='https://pshealthpunjab.gov.pk/Home/BHU'
FIELDS=['Id','HFMISCode','Name','FullName','DistrictName','TehsilName','HFTypeName',
        'Address','Latitude','Longitude','UcName','IsActive','Status']

def run(root,districts=None):
    districts=['Lahore','Kasur'] if districts is None else districts
    folder=root/'raw/person_a'; folder.mkdir(parents=True,exist_ok=True)
    records=[]; requests_meta=[]
    for district in districts:
        snapshot=folder/f'official_{district.lower()}.json'
        if snapshot.exists():
            data=json.loads(snapshot.read_text(encoding='utf-8')); records.extend(data['records']); continue
        all_rows=[]; page=1; expected=None
        while expected is None or len(all_rows)<expected:
            body=dict(Page=page,PageSize='100',TotalRecords=0,Search=district,SortByFieldName='',SortBy='asc')
            r=requests.post(ENDPOINT,json=body,headers={'User-Agent':'RaiwindTransect/1.0 (academic research)'},timeout=60)
            r.raise_for_status(); data=r.json()
            if data.get('Err')!='N': raise RuntimeError(f'Official directory error: {data.get("Err")}')
            rows=data.get('res',[]); expected=int(data['totalCont'])
            if not rows and len(all_rows)<expected: raise ValueError('Incomplete official pagination')
            all_rows.extend([{k:row.get(k) for k in FIELDS} for row in rows])
            requests_meta.append(dict(district=district,page=page,response_sha256=hashlib.sha256(r.content).hexdigest()))
            page+=1
            if page>50: raise ValueError('Unexpected pagination size')
            if len(all_rows)<expected: time.sleep(1)
        if len({str(x['Id']) for x in all_rows})!=len(all_rows): raise ValueError('Duplicate official pagination')
        write_json(snapshot,dict(source_url=PAGE,endpoint=ENDPOINT,retrieved_at=datetime.now(timezone.utc).isoformat(),
            total_reported=expected,records=all_rows,note='Public facility fields only; staff and contact fields omitted'))
        records.extend(all_rows)
    rows=[]
    for r in records:
        if r['DistrictName'] not in districts: continue
        stable=r.get('HFMISCode') or r['Id']
        rows.append(dict(fac_id='BHU_'+str(stable),name=r['FullName'] or r['Name'],district=r['DistrictName'],
            tehsil=r['TehsilName'] or '',source_tehsil=r['TehsilName'] or '',union_council=r['UcName'] or '',
            address=r['Address'] or r['FullName'] or r['Name'],lat=r['Latitude'],lon=r['Longitude'],source='official',
            source_url=PAGE,source_record_id=r['Id'],source_active=r['IsActive'],
            inventory_status='official_directory_requires_location_and_operation_validation'))
    df=pd.DataFrame(rows); source=folder/('official_bhu_export.csv' if districts==['Lahore','Kasur'] else 'official_buffer_districts_export.csv')
    if not source.exists(): df.to_csv(source,index=False)
    imported=import_list(root,source,districts=districts)
    if not (folder/'official_requests.json').exists():
        write_json(folder/'official_requests.json',dict(endpoint=ENDPOINT,requests=requests_meta,
            rows=len(imported),counts=imported.district.value_counts().to_dict()))
    snapshots=[]
    for district in districts:
        path=folder/f'official_{district.lower()}.json'
        saved=json.loads(path.read_text(encoding='utf-8'))
        snapshots.append(dict(district=district,retrieved_at=saved['retrieved_at'],
            rows=len(saved['records']),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    write_json(folder/'official_inventory_manifest.json',dict(endpoint=ENDPOINT,
        districts=districts,rows=len(imported),snapshots=snapshots))
    return imported

def main():
    p=parser(__doc__); p.add_argument('--include-neighbours',action='store_true')
    a=p.parse_args(); districts=['Lahore','Kasur','Sheikhupura','Nankana Sahib','Okara'] if a.include_neighbours else None
    print(f'Imported {len(run(a.root,districts))} official directory records')
if __name__=='__main__': main()
