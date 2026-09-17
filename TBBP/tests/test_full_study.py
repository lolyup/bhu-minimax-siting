from pathlib import Path
import runpy
import numpy as np
import pytest
fixture=runpy.run_path(str(Path(__file__).parent/'person_a/test_pipeline.py'))['fixture']

def test_objective_overlap():
    from src.evaluate.b8_objective_fit import jaccard
    a=np.array([1,0,1],bool); b=np.array([1,1,0],bool)
    assert jaccard(a,b)==pytest.approx(1/3)
    assert jaccard(a,b,[10,2,3])==pytest.approx(10/15)
    assert jaccard(np.zeros(2,bool),np.zeros(2,bool))==1

def test_full_evaluation_and_sensitivity(tmp_path):
    from src.solve.a_pipeline import run as pipeline
    from src.evaluate.b8_objective_fit import run as fit
    from src.evaluate.b9_sensitivity import run as sensitivity
    from src.evaluate.b10_results_table import run as table
    from src.evaluate.b11_charts import run as charts
    fixture(tmp_path); pipeline(tmp_path,20,build_matrices=True)
    assert len(fit(tmp_path))==3
    rows=table(tmp_path); total=rows[rows.tehsil=='ALL'].iloc[0]
    assert total['pop']==pytest.approx(rows[rows.tehsil!='ALL']['pop'].sum())
    cases=sensitivity(tmp_path,time_limit=10).set_index('case')
    assert cases.loc['baseline','gap_pts']==pytest.approx(cases.loc['pop_high','gap_pts'])
    assert cases.loc['baseline','gap_pts']==pytest.approx(cases.loc['pop_low','gap_pts'])
    assert cases.loc['slow_roads','cov_actual']<=cases.loc['baseline','cov_actual']
    assert cases.loc['threshold_15','cov_actual']<=cases.loc['threshold_45','cov_actual']
    charts(tmp_path)
    assert (tmp_path/'figures/b11_sensitivity.png').exists()
    from src.evaluate.b12_verify import run as verify
    proof=verify(tmp_path,replay=True)
    assert proof['analytical_replay']['status']=='passed'

def test_parallel_edges_take_minimum():
    import networkx as nx
    import geopandas as gpd
    from shapely.geometry import Point
    from src.solve.a_travel_matrix import route
    g=nx.MultiDiGraph(crs='EPSG:4326'); g.add_node('a',x=74.,y=31.); g.add_node('b',x=74.001,y=31.)
    g.add_edge('a','b',travel_time=60.); g.add_edge('a','b',travel_time=600.)
    d=gpd.GeoDataFrame(geometry=[Point(74.,31.),Point(74.001,31.)],crs=4326)
    tt,_=route(g,d,d)
    assert tt[0,1]==pytest.approx(1)
    assert np.isinf(tt[1,0])
