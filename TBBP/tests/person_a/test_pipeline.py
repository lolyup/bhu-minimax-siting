from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import networkx as nx
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point,box
from src.solve.a_runtime import save_layer,load_times
from src.solve.a_travel_matrix import route,run as travel
from src.solve.a_pipeline import run as pipeline
from src.facilities.a5_candidates import run as candidates
from src.facilities.a2_geocode import geocode
from src.facilities.a3_crosscheck import crosscheck

def fixture(root):
    for folder in ['processed','interim','raw']: (root/folder).mkdir(parents=True)
    area=gpd.GeoDataFrame(geometry=[box(429900,3469900,431500,3471500)],crs=32643).to_crs(4326)
    save_layer(area,root/'processed/study_area.gpkg','area')
    buf=area.to_crs(32643); buf.geometry=buf.buffer(15000)
    save_layer(buf,root/'processed/study_area.gpkg','area_buffered')
    area['tehsil']='Demo'; area['district']='Synthetic'; save_layer(area,root/'processed/study_area.gpkg','tehsils')
    pts=[Point(x,y) for x in [430000,430500,431000] for y in [3470000,3470500,3471000]]
    d=gpd.GeoDataFrame(dict(cell_id=list(range(9)),pop=[20,50,80,100,300,100,200,50,10],tehsil=['Demo']*9,
        rwi_tercile=[1,1,1,2,2,2,3,3,3]),geometry=pts,crs=32643).to_crs(4326)
    save_layer(d,root/'processed/demand.gpkg','demand')
    f=d.iloc[[0,1]][['tehsil','geometry']].copy().reset_index(drop=True)
    f['fac_id']=['F0','F1']; f['in_buffer']=False; save_layer(f,root/'processed/facilities.gpkg','facilities')
    with rasterio.open(root/'interim/builtup.tif','w',driver='GTiff',width=6,height=6,count=1,dtype='uint8',crs=32643,
                       transform=from_origin(429750,3471750,500,500),nodata=255) as r: r.write(np.ones((6,6),np.uint8),1)
    graph=nx.MultiDiGraph(crs='EPSG:4326')
    for i,p in enumerate(d.geometry): graph.add_node(str(i),x=p.x,y=p.y)
    for i in range(9):
        for j in range(9):
            if abs(i-j)==3 or (i//3==j//3 and abs(i-j)==1): graph.add_edge(str(i),str(j),travel_time=600.,highway='primary')
    nx.write_graphml(graph,root/'processed/roads.graphml')
    return d,f

def test_full_pipeline(tmp_path):
    d,f=fixture(tmp_path)
    protected=['processed/demand.gpkg','processed/study_area.gpkg','processed/roads.graphml','interim/builtup.tif']
    before={p:hashlib.sha256((tmp_path/p).read_bytes()).hexdigest() for p in protected}
    status=pipeline(tmp_path,20,build_matrices=True)
    assert status['ready']
    result=json.loads((tmp_path/'processed/comparison.json').read_text())
    assert 0<=result['current_pct_of_achievable']<=100
    assert result['solver_status']=='OPTIMAL'
    assert (tmp_path/'figures/person_a/objectives.png').exists()
    html=(tmp_path/'person_a/site/index.html').read_text(encoding='utf-8')
    assert '<svg' in html and 'pending' not in html
    assert all(hashlib.sha256((tmp_path/p).read_bytes()).hexdigest()==v for p,v in before.items())

def test_directed_travel_and_snap():
    graph=nx.DiGraph(crs='EPSG:4326'); graph.add_node('a',x=74.,y=31.); graph.add_node('b',x=74.001,y=31.)
    graph.add_edge('a','b',travel_time=120.)
    d=gpd.GeoDataFrame(geometry=[Point(74.,31.),Point(74.001,31.)],crs=4326)
    matrix,_=route(graph,d,d,max_snap_m=100)
    assert matrix[0,1]==pytest.approx(2)
    assert np.isinf(matrix[1,0])
    far=gpd.GeoDataFrame(geometry=[Point(75.,31.)],crs=4326)
    assert np.isinf(route(graph,far,d,max_snap_m=100)[0]).all()

def test_matrix_reordering_and_geometry_change_rejected(tmp_path):
    d,f=fixture(tmp_path); s=candidates(tmp_path); travel(tmp_path)
    with pytest.raises(ValueError,match='order mismatch'):
        load_times(tmp_path,'tt_candidates.npz',d.iloc[::-1],s,'site_id','site_ids')
    moved=d.copy(); moved.loc[0,'geometry']=Point(74,31)
    with pytest.raises(ValueError,match='geometry changed'):
        load_times(tmp_path,'tt_candidates.npz',moved,s,'site_id','site_ids')

def test_ambiguous_geocode_never_picked():
    f=pd.DataFrame([dict(fac_id='F0',name='BHU Test',district='Kasur')])
    ref=pd.DataFrame([dict(name='BHU Test',lat=31,lon=74)]*2)
    out=geocode(f,ref)
    assert out.geocode_conf.iloc[0]=='failed'
    assert not out.verified.iloc[0]

def test_match_requires_distance_and_name():
    f=pd.DataFrame([dict(fac_id='F0',name='BHU Test',lat=31,lon=74)])
    ref=pd.DataFrame([dict(name='BHU Test',lat=32,lon=74)])
    assert crosscheck(f,ref).match_status.iloc[0]=='no_match'

def test_missing_inputs_do_not_invent_results(tmp_path):
    r=pipeline(tmp_path,20,check_only=True)
    assert not r['ready']
    assert not (tmp_path/'processed/comparison.json').exists()
    assert 'Coverage results are pending' in (tmp_path/'person_a/site/index.html').read_text()

def test_stale_population_result_rejected(tmp_path):
    from src.solve.a7_solve_exact import run as solve
    from src.solve.a8_solve_greedy import run as compare
    d,f=fixture(tmp_path); candidates(tmp_path); travel(tmp_path); solve(tmp_path)
    d.loc[0,'pop']+=100
    save_layer(d,tmp_path/'processed/demand.gpkg','demand')
    with pytest.raises(ValueError,match='Inputs changed'): compare(tmp_path)

def test_zero_coordinate_is_unresolved():
    f=pd.DataFrame([dict(fac_id='X',name='BHU Example',district='Lahore',lat=0,lon=0)])
    out=geocode(f,pd.DataFrame(columns=['name','lat','lon']))
    assert out.geocode_conf.iloc[0]=='failed' and pd.isna(out.lat.iloc[0])

def test_human_verification_gate(tmp_path):
    from src.facilities.a4_validate import run as validate
    (tmp_path/'interim').mkdir()
    pd.DataFrame([dict(fac_id='X',name='BHU Example',address='Example',lat=31,lon=74)]).to_csv(tmp_path/'interim/bhu_geocoded.csv',index=False)
    with pytest.raises(ValueError,match='human review'): validate(tmp_path)
    assert (tmp_path/'interim/facility_review_queue.csv').exists()
    assert not (tmp_path/'processed/facilities.gpkg').exists()
