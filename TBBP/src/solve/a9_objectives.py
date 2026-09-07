"""A9: population, poorest tercile, and exponential major-road proximity weights."""
import numpy as np
from src import config as C
import geopandas as gpd
import pandas as pd
import networkx as nx
from shapely.geometry import LineString
from shapely import wkt
from src.solve.a_runtime import parser,inputs,save_layer,write_json
from src.solve.a_mclp import exact

def objective_weights(d,objective,roads=None,decay_m=1000):
    pop=d['pop'].to_numpy(float)
    if objective=='population': return pop
    if objective=='poorest':
        if 'rwi_tercile' not in d or not d.rwi_tercile.isin([1,2,3]).all(): raise ValueError('Valid Person B rwi_tercile required')
        return pop*d.rwi_tercile.eq(1).to_numpy()
    if objective!='road_access': raise ValueError(objective)
    if roads is None or not roads.exists(): raise FileNotFoundError('roads.graphml required')
    graph=nx.read_graphml(roads); lines=[]
    for u,v,data in graph.edges(data=True):
        if any(h in str(data.get('highway','')) for h in ['motorway','trunk','primary','secondary']):
            lines.append(wkt.loads(data['geometry']) if data.get('geometry') else LineString([
                (float(graph.nodes[u]['x']),float(graph.nodes[u]['y'])),(float(graph.nodes[v]['x']),float(graph.nodes[v]['y']))]))
    if not lines: raise ValueError('No major-road geometries')
    union=gpd.GeoSeries(lines,crs=graph.graph.get('crs','EPSG:4326')).to_crs(32643).union_all()
    return pop*np.exp(-d.to_crs(32643).geometry.distance(union).to_numpy()/decay_m)

def run(root,threshold=C.THRESHOLD_MIN,time_limit=600):
    if not np.isfinite(threshold) or threshold<=0: raise ValueError('Invalid threshold')
    d,s,f,tt,actual,k,fixed=inputs(root); frames=[]; results={}
    for objective in ['population','poorest','road_access']:
        try:
            result=exact(tt<=threshold,objective_weights(d,objective,root/'processed/roads.graphml'),k,fixed,time_limit)
            frame=s.iloc[result['selected']].copy(); frame['objective']=objective; frames.append(frame)
            result['threshold_min']=threshold; results[objective]=result
        except (ValueError,FileNotFoundError) as e:
            if objective=='population': raise
            results[objective]={'status':'UNAVAILABLE','reason':str(e)}
    save_layer(gpd.GeoDataFrame(pd.concat(frames,ignore_index=True),crs=s.crs),root/'processed/solutions_by_objective.gpkg','solutions')
    write_json(root/'processed/solutions_by_objective.json',results); return results

def main():
    p=parser(__doc__); p.add_argument('--time-limit-s',type=float,default=600)
    a=p.parse_args(); run(a.root,a.threshold_min,a.time_limit_s)
if __name__=='__main__': main()
