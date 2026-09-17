"""Shared J1 routing implementation, also available under Person A's entry point.

Directed demand-to-facility shortest paths. Edges use seconds; output minutes.
Snap connectors at 5 km/h are included. Long snaps are unreachable, never zero.
"""
import hashlib
import numpy as np
import networkx as nx
import geopandas as gpd
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from src.solve.a_runtime import parser,read_layer,write_json,digest

def route(graph,demand,sites,max_snap_m=1000,connector_kph=5,max_matrix_mb=512):
    if not graph.is_directed(): raise ValueError('Directed road graph required')
    if connector_kph<=0 or max_snap_m<0: raise ValueError('Invalid snapping options')
    if len(demand)*len(sites)*4>max_matrix_mb*1024**2: raise ValueError('Matrix memory limit exceeded; thin candidates with explicit review')
    nodes=list(graph.nodes)
    if not nodes: raise ValueError('Empty road graph')
    for _,_,data in graph.edges(data=True):
        value=float(data.get('travel_time',float('nan')))
        if not np.isfinite(value) or value<0: raise ValueError('Every edge needs non-negative travel_time in seconds')
        data['travel_time']=value
    node_points=gpd.GeoSeries(gpd.points_from_xy([float(graph.nodes[n]['x']) for n in nodes],
        [float(graph.nodes[n]['y']) for n in nodes]),crs=graph.graph.get('crs','EPSG:4326')).to_crs(32643)
    tree=cKDTree(np.column_stack([node_points.x,node_points.y]))
    def snap(g):
        m=g.to_crs(32643); return tree.query(np.column_stack([m.geometry.x,m.geometry.y]))
    dd,di=snap(demand); sd,si=snap(sites)
    matrix=np.full((len(demand),len(sites)),np.inf,dtype=np.float32)
    # Reverse graph: paths from each site equal original demand -> site times.
    # Min over parallel directed edges (sparse constructors otherwise SUM them).
    position={n:i for i,n in enumerate(nodes)}; weights={}
    for u,v,data in graph.edges(data=True):
        key=(position[v],position[u])
        weights[key]=min(weights.get(key,np.inf),float(data['travel_time']))
    rr=np.fromiter((p[0] for p in weights),dtype=np.int32)
    cc=np.fromiter((p[1] for p in weights),dtype=np.int32)
    cost=np.fromiter(weights.values(),dtype=float)
    rev=csr_matrix((cost,(rr,cc)),shape=(len(nodes),len(nodes)))
    targets=np.unique(si[sd<=max_snap_m])
    for n,target in enumerate(targets):
        if n%100==0: print(f'Routing target {n+1}/{len(targets)}',flush=True)
        distances=dijkstra(rev,directed=True,indices=int(target))
        base=distances[di]/60
        for col in np.flatnonzero((si==target)&(sd<=max_snap_m)):
            values=base+(dd+sd[col])/(connector_kph*1000/60)
            values[dd>max_snap_m]=np.inf; matrix[:,col]=values
    return matrix,dict(max_snap_m=max_snap_m,connector_kph=connector_kph,
        max_demand_snap_m=float(dd.max()),max_site_snap_m=float(sd.max()),
        rejected_demand_snaps=int((dd>max_snap_m).sum()),rejected_site_snaps=int((sd>max_snap_m).sum()))

def run(root,max_snap_m=1000,connector_kph=5):
    d=read_layer(root,'demand.gpkg','demand',['cell_id'])
    s=read_layer(root,'candidates.gpkg','candidates',['site_id'])
    f=read_layer(root,'facilities.gpkg','facilities',['fac_id'])
    path=root/'processed/roads.graphml'; graph=nx.read_graphml(path)
    reports={}
    for name,sites,key,idcol in [('candidates',s,'site_ids','site_id'),('actual',f,'fac_ids','fac_id')]:
        matrix,report=route(graph,d,sites,max_snap_m,connector_kph)
        np.savez_compressed(root/f'processed/tt_{name}.npz',matrix=matrix,cell_ids=d.cell_id.to_numpy(),
            **{key:sites[idcol].to_numpy(dtype=str) if idcol=='fac_id' else sites[idcol].to_numpy()},
            demand_sha256=digest(d,'cell_id'),sites_sha256=digest(sites,idcol),units='minutes')
        reports[name]=report
    write_json(root/'processed/travel_matrix.meta.json',dict(road_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        direction='demand_to_facility',edge_units='seconds',matrix_units='minutes',snapping=reports,
        validation_status='modelled_not_empirically_validated'))

def main():
    p=parser(__doc__); p.add_argument('--max-snap-m',type=float,default=1000); p.add_argument('--connector-kph',type=float,default=5)
    a=p.parse_args(); run(a.root,a.max_snap_m,a.connector_kph)
if __name__=='__main__': main()
