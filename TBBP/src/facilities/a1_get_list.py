"""A1: import official BHU CSV or the historical Punjab EPI PDF with provenance.

The EPI list is a seed inventory, not evidence of current operation/completeness.
No facility coordinates or post-2024 tehsils are guessed from old addresses.
"""
import hashlib
import re
import pandas as pd
from src.solve.a_runtime import parser,write_json

SOURCE='https://www.epi.gov.pk/wp-content/uploads/2021/09/list-of-epi-centres-punjab.pdf'

def norm(value): return ' '.join(re.findall(r'\w+',str(value).lower()))

def parse_pdf(path):
    import pdfplumber
    rows=[]
    with pdfplumber.open(path) as pdf:
        for number,page in enumerate(pdf.pages,1):
            text=page.extract_text() or ''
            if not re.search(r'Punjab\s+(Kasur|Lahore)\b',text): continue
            for table in page.extract_tables():
                for row in table:
                    if len(row)<5: continue
                    row=[' '.join((v or '').split()) for v in row]
                    if row[1] not in ['Kasur','Lahore']: continue
                    for part in re.split(r'[,;]',row[4]):
                        if not re.search(r'\bBHU\b|Basic Health Unit',part,re.I): continue
                        name=part.strip()
                        rows.append(dict(name=name,district=row[1],tehsil='',source_tehsil=row[2],
                            union_council=row[3],address=', '.join([name,row[3],row[2],row[1],'Pakistan']),
                            source='official',source_url=SOURCE,source_page=number,source_record=row[4],
                            inventory_status='historical_seed_requires_current_verification'))
    return pd.DataFrame(rows)

def run(root,source,districts=('Lahore','Kasur')):
    df=parse_pdf(source) if source.suffix.lower()=='.pdf' else pd.read_csv(source,dtype=str).fillna('')
    if not {'name','district','address'}<=set(df): raise ValueError('Source needs name, district, address')
    df=df[df.district.isin(districts)].copy()
    if df.empty: raise ValueError('No Lahore/Kasur BHUs found')
    for col in ['tehsil','union_council','source']:
        if col not in df: df[col]='official' if col=='source' else ''
    if 'fac_id' not in df:
        df['fac_id']=['BHU_'+hashlib.sha256((norm(d)+'|'+norm(n)).encode()).hexdigest()[:12] for d,n in zip(df.district,df.name)]
    duplicates=df[df.fac_id.duplicated(keep=False)].copy()
    out=root/'interim'; out.mkdir(parents=True,exist_ok=True)
    duplicates.to_csv(out/'bhu_duplicate_review.csv',index=False)
    df=df.drop_duplicates('fac_id').reset_index(drop=True)
    df.to_csv(out/'bhu_list.csv',index=False)
    write_json(out/'bhu_source_manifest.json',dict(source_file=source.name,
        sha256=hashlib.sha256(source.read_bytes()).hexdigest(),rows=len(df),
        counts=df.district.value_counts().to_dict(),complete_current_inventory=False,
        notes='Source entries only; duplicate groups retained for review; no completeness or current operation claim.'))
    return df

def main():
    from pathlib import Path
    p=parser(__doc__); p.add_argument('--source',required=True,type=Path)
    a=p.parse_args(); print(f'Imported {len(run(a.root,a.source))} seed records')
if __name__=='__main__': main()
