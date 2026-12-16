"""Person A contracts and CLI options; shared configuration is read only."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import geopandas as gpd
from src import config as C

def parser(description):
    p=argparse.ArgumentParser(description=description)
    p.add_argument('--root',type=Path,default=C.ROOT)
    p.add_argument('--threshold-min',type=float,default=C.THRESHOLD_MIN)
    return p

def read_layer(root,filename,layer,columns):
    path=Path(root)/'processed'/filename
    if not path.exists(): raise FileNotFoundError(f'Required input missing: {path}')
    g=gpd.read_file(path,layer=layer)
    if g.crs is None or g.crs.to_epsg()!=4326: raise ValueError(f'{filename}: expected EPSG:4326')
    if set(columns)-set(g.columns): raise ValueError(f'{filename}: missing {set(columns)-set(g.columns)}')
    if g.empty or g.geometry.isna().any() or g.geometry.is_empty.any() or not g.geometry.is_valid.all():
        raise ValueError(f'{filename}: empty or invalid geometries')
    return g

def digest(g,id_col):
    h=hashlib.sha256()
    for ident,geom in zip(g[id_col],g.geometry):
        h.update(str(ident).encode()); h.update(b'\0'); h.update(geom.wkb)
    return h.hexdigest()

def problem_digest(d,s,f,tt,actual):
    h=hashlib.sha256()
    for frame,key in [(d,'cell_id'),(s,'site_id'),(f,'fac_id')]: h.update(digest(frame,key).encode())
    h.update(d['pop'].to_numpy(dtype=np.float64).tobytes())
    h.update(tt.tobytes()); h.update(actual.tobytes())
    h.update(bools(f.in_buffer).tobytes())
    return h.hexdigest()

def load_times(root,filename,demand,sites,id_col,key):
    with np.load(Path(root)/'processed'/filename,allow_pickle=False) as d:
        for field,expected in [('cell_ids',demand.cell_id.to_numpy()),(key,sites[id_col].to_numpy())]:
            if field not in d or not np.array_equal(d[field].astype(str),expected.astype(str)):
                raise ValueError(f'{filename}: {field} order mismatch; rebuild J1')
        for field,frame,ident in [('demand_sha256',demand,'cell_id'),('sites_sha256',sites,id_col)]:
            if field in d and str(d[field].item())!=digest(frame,ident):
                raise ValueError(f'{filename}: geometry changed; rebuild J1')
        if 'units' in d and str(d['units'].item())!='minutes': raise ValueError('Expected minutes')
        matrix=d['matrix'].copy()
    if matrix.shape!=(len(demand),len(sites)) or np.isnan(matrix).any() or (matrix<0).any():
        raise ValueError(f'{filename}: invalid matrix')
    return matrix

def bools(series):
    def parse(x):
        if str(x).lower() in ('true','1','1.0'): return True
        if str(x).lower() in ('false','0','0.0'): return False
        raise ValueError(f'Invalid boolean {x!r}')
    return series.map(parse).to_numpy(bool)

def inputs(root):
    d=read_layer(root,'demand.gpkg','demand',['cell_id','pop','tehsil'])
    # Raster-backed columns may be float32; aggregate with float64 consistently.
    d['pop']=d['pop'].astype(np.float64)
    s=read_layer(root,'candidates.gpkg','candidates',['site_id','is_existing','fac_id'])
    f=read_layer(root,'facilities.gpkg','facilities',['fac_id','in_buffer','tehsil'])
    for frame,key in [(d,'cell_id'),(s,'site_id'),(f,'fac_id')]:
        if frame[key].isna().any() or frame[key].duplicated().any(): raise ValueError(f'{key}: duplicate/null IDs')
        if not (frame.geom_type=='Point').all(): raise ValueError(f'{key}: expected Point geometries')
    if not np.isfinite(d['pop']).all() or (d['pop']<0).any() or d['pop'].sum()<=0: raise ValueError('Invalid population')
    tt=load_times(root,'tt_candidates.npz',d,s,'site_id','site_ids')
    actual=load_times(root,'tt_actual.npz',d,f,'fac_id','fac_ids')
    ex=bools(s.is_existing); ids=s.loc[ex,'fac_id'].astype(str)
    if ids.duplicated().any() or set(ids)!=set(f.fac_id.astype(str)): raise ValueError('Include every actual facility exactly once among candidates')
    outside=set(f.loc[bools(f.in_buffer),'fac_id'].astype(str))
    fixed=np.flatnonzero(ex & s.fac_id.astype(str).isin(outside).to_numpy()).tolist()
    area=read_layer(root,'study_area.gpkg','area',[]).union_all()
    internal=~bools(f.in_buffer)
    if not np.array_equal(f.geometry.map(area.covers).to_numpy(),internal): raise ValueError('Facility buffer flags disagree with study boundary')
    if not s.loc[~ex,'geometry'].map(area.covers).all(): raise ValueError('New candidates must be inside study area')
    for i,fac in f.iterrows():
        j=np.flatnonzero(ex & (s.fac_id.astype(str).to_numpy()==str(fac.fac_id)))[0]
        if not np.allclose(actual[:,i],tt[:,j]): raise ValueError('Travel times disagree at existing facilities')
    return d,s,f,tt,actual,len(f)-len(outside),fixed

def covered(times,selected,threshold):
    if not np.isfinite(threshold) or threshold<=0: raise ValueError('Threshold must be positive')
    return (times[:,selected]<=threshold).any(axis=1) if len(selected) else np.zeros(len(times),bool)

def write_json(path,data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf-8')

def save_layer(frame,path,layer):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    frame.to_crs(4326).to_file(path,layer=layer,driver='GPKG')
