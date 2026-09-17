import numpy as np
import pytest
import networkx as nx
import geopandas as gpd
from shapely.geometry import Point,LineString
from src.expansion.routing import route

def points(xs,ys=None):
    return gpd.GeoDataFrame(geometry=[Point(x,y) for x,y in zip(xs,ys or [0]*len(xs))],crs=32643)

def line_graph(reverse=False):
    g=nx.MultiDiGraph(crs='EPSG:32643'); g.add_node('a',x=0,y=0); g.add_node('b',x=10000,y=0)
    geom=LineString([(0,0),(10000,0)]).wkt
    g.add_edge('a','b',travel_time=600,geometry=geom)
    if reverse: g.add_edge('b','a',travel_time=1200,geometry=geom)
    return g

def test_partial_long_edge_direction_and_cost():
    t,ds,ss,_,_=route(line_graph(),points([2500,7500]),points([2500,7500]))
    np.testing.assert_allclose(t[[0,1],[0,1]],0)
    assert t[0,1]==300
    assert np.isinf(t[1,0])
    assert ds.max()==0 and ss.max()==0

def test_reverse_parallel_edges_preserve_cost():
    g=line_graph(True)
    g.add_edge('a','b',travel_time=1200,geometry=LineString([(0,0),(10000,0)]).wkt)
    t,*_=route(g,points([2500,7500]),points([2500,7500]))
    assert t[0,1]==300 and t[1,0]==600

def test_connectors_separate_and_rejected_by_segment_distance():
    t,ds,ss,_,_=route(line_graph(),points([2500,2500],[100,1001]),points([7500],[50]))
    assert t[0,0]==300 and np.isinf(t[1,0])
    assert ds[0]==100 and ss[0]==50
    # Changing driving speed does not change 1.8 minutes of connectors.
    assert t[0,0]/60/.75+(ds[0]+ss[0])/(5000/60)==pytest.approx(8.466666666666667)

def test_intersection_and_existing_duplicate_point_consistency():
    g=line_graph(True); g.add_node('c',x=10000,y=5000)
    g.add_edge('b','c',travel_time=300)
    t,*_=route(g,points([10000,5000],[0,0]),points([10000,10000],[2500,2500]))
    np.testing.assert_allclose(t,[[150,150],[450,450]])

def test_disconnected_parallel_streets_are_not_merged():
    g=line_graph(); g.add_node('c',x=0,y=20); g.add_node('d',x=10000,y=20)
    g.add_edge('c','d',travel_time=600)
    t,*_=route(g,points([2500],[0]),points([7500],[20]))
    assert np.isinf(t[0,0])
