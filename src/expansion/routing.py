"""Directed partial-edge routing; road time and off-network time kept separate.

Nearest eligible segment, not nearest simplified graph vertex. Attachments split
all identical parallel/reverse edges with the same endpoint IDs, preserving each
direction and cost. Geometrically coincident but topologically distinct roads are
not merged. Off-network connectors remain model assumptions, not verified paths.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import networkx as nx
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from shapely import STRtree,wkt
from shapely.geometry import LineString,Point
from src.solve.a_runtime import read_layer,digest,write_json,bools

VERSION='segment-split-v2.0'
SPEEDS=[0.75,1.0,1.25]
THRESHOLDS=[15,20,30]
BUDGETS=[1,3,5]

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''): h.update(block)
    return h.hexdigest()

def prepare(graph,points,max_snap_m=1000):
    if not graph.is_directed(): raise ValueError('Directed graph required')
    if points.crs is None or max_snap_m<0: raise ValueError('Invalid points/snapping')
    nodes=list(graph); pos={n:i for i,n in enumerate(nodes)}
    if not nodes: raise ValueError('Empty graph')
    crs=graph.graph.get('crs','EPSG:4326')
    nodegeo=gpd.GeoSeries([Point(float(graph.nodes[n]['x']),float(graph.nodes[n]['y'])) for n in nodes],crs=crs).to_crs(32643)
    coords=np.array([(p.x,p.y) for p in nodegeo])
    records=[]; lines=[]; original={}; skipped_loops=0
    def put(table,u,v,value): table[(u,v)]=min(table.get((u,v),np.inf),value)
    for u,v,data in graph.edges(data=True):
        time=float(data.get('travel_time',np.nan))
        if not np.isfinite(time) or time<0: raise ValueError('Invalid road travel time')
        ui,vi=pos[u],pos[v]; put(original,ui,vi,time)
        if u==v:
            skipped_loops+=1; continue
        geom=data.get('geometry')
        line=wkt.loads(geom) if isinstance(geom,str) else geom
        if line is None: line=LineString([(float(graph.nodes[u]['x']),float(graph.nodes[u]['y'])),(float(graph.nodes[v]['x']),float(graph.nodes[v]['y']))])
        if line.geom_type!='LineString' or line.is_empty: raise ValueError('Expected nonempty road LineString')
        lines.append(line); records.append((ui,vi,time))
    metric=gpd.GeoSeries(lines,crs=crs).to_crs(32643).normalize()
    groups=[]; lookup={}
    for (ui,vi,time),line in zip(records,metric):
        if line.length<=0: continue
        key=(min(ui,vi),max(ui,vi),line.wkb)
        if key not in lookup:
            lookup[key]=len(groups); groups.append(dict(line=line,edges=[]))
        group=groups[lookup[key]]
        start=np.array(line.coords[0]); end=np.array(line.coords[-1])
        forward=np.linalg.norm(start-coords[ui])<=np.linalg.norm(end-coords[ui])
        if min(np.linalg.norm(start-coords[ui]),np.linalg.norm(end-coords[ui]))>2:
            raise ValueError('Geometry endpoint disagrees with graph node')
        group['edges'].append((ui,vi,time,forward))
    if not groups: raise ValueError('No non-loop road segments available')
    pm=points.to_crs(32643)
    tree=STRtree([v['line'] for v in groups])
    ix,distances=tree.query_nearest(pm.geometry.to_numpy(),all_matches=True,return_distance=True)
    chosen=np.full(len(pm),-1,int); snap=np.full(len(pm),np.inf); tie_count=np.zeros(len(pm),int)
    for i,j,dist in zip(ix[0],ix[1],distances):
        tie_count[i]+=1
        if chosen[i]<0 or j<chosen[i]: chosen[i]=j; snap[i]=dist
    if (chosen<0).any(): raise ValueError('Missing nearest segment')
    attachments=np.full(len(pm),-1,int); split={}; nextnode=len(nodes)
    for i,j in enumerate(chosen):
        if snap[i]>max_snap_m: continue
        line=groups[j]['line']; q=float(line.project(pm.geometry.iloc[i])); length=line.length
        ui,vi,_,forward=groups[j]['edges'][0]; first,last=(ui,vi) if forward else (vi,ui)
        if q<=1e-6: attachments[i]=first; continue
        if length-q<=1e-6: attachments[i]=last; continue
        key=round(q,6); cuts=split.setdefault(j,{})
        if key not in cuts: cuts[key]=nextnode; nextnode+=1
        attachments[i]=cuts[key]
    for j,cuts in split.items():
        group=groups[j]; length=group['line'].length
        ui,vi,_,forward=group['edges'][0]; first,last=(ui,vi) if forward else (vi,ui)
        ordered=[(0.,first)]+sorted(cuts.items())+[(length,last)]
        for u,v,time,forward in group['edges']:
            for (a,na),(b,nb) in zip(ordered[:-1],ordered[1:]):
                cost=(b-a)/length*time
                put(original,na if forward else nb,nb if forward else na,cost)
    # Reverse sparse graph: site -> demand equals original demand -> site.
    rr=np.fromiter((v for u,v in original),dtype=np.int32)
    cc=np.fromiter((u for u,v in original),dtype=np.int32)
    costs=np.fromiter(original.values(),dtype=float)
    rev=csr_matrix((costs,(rr,cc)),shape=(nextnode,nextnode))
    qa=pd.DataFrame(dict(segment_group=chosen,snap_m=snap,attachment_node=attachments,nearest_segment_ties=tie_count))
    meta=dict(original_nodes=len(nodes),augmented_nodes=nextnode,physical_segment_groups=len(groups),
        self_loop_edges_excluded_from_attachment=skipped_loops,rejected_attachments=int((attachments<0).sum()),
        nearest_segment_tie_points=int((tie_count>1).sum()))
    return rev,attachments,snap,qa,meta

def route(graph,demand,sites,max_snap_m=1000):
    pts=gpd.GeoDataFrame(geometry=pd.concat([demand.geometry,sites.geometry],ignore_index=True),crs=demand.crs)
    rev,attach,snap,qa,meta=prepare(graph,pts,max_snap_m)
    n=len(demand); da=attach[:n]; sa=attach[n:]
    result=np.full((n,len(sites)),np.inf,dtype=np.float32)
    targets=np.unique(sa[sa>=0])
    for i,target in enumerate(targets):
        if i%100==0: print(f'Partial-edge routing {i+1}/{len(targets)}',flush=True)
        dist=dijkstra(rev,indices=int(target),directed=True)
        values=dist[np.maximum(da,0)]; values[da<0]=np.inf
        result[:,sa==target]=values[:,None]
    return result,snap[:n],snap[n:],qa,meta

def tables(root):
    d=read_layer(root,'demand.gpkg','demand',['cell_id','pop','tehsil','rwi_tercile']); d['pop']=d['pop'].astype(float)
    s=read_layer(root,'candidates.gpkg','candidates',['site_id','is_existing','fac_id'])
    f=read_layer(root,'facilities.gpkg','facilities',['fac_id','in_buffer'])
    for g,key in [(d,'cell_id'),(s,'site_id'),(f,'fac_id')]:
        if g[key].isna().any() or g[key].duplicated().any(): raise ValueError('Duplicate/null IDs')
    if not np.isfinite(d['pop']).all() or (d['pop']<0).any() or d['pop'].sum()<=0: raise ValueError('Invalid population')
    ex=bools(s.is_existing)
    if set(s.loc[ex,'fac_id'])!=set(f.fac_id): raise ValueError('Existing clinic mismatch')
    for _,fac in f.iterrows():
        matches=s[ex & s.fac_id.eq(fac.fac_id).to_numpy()]
        if len(matches)!=1 or not matches.geometry.iloc[0].equals_exact(fac.geometry,1e-10): raise ValueError('Facility geometry mismatch')
    return d,s,f

def run(root):
    root=Path(root); dest=root/'expansion'; dest.mkdir(exist_ok=True)
    d,s,f=tables(root); graphfile=root/'processed/roads.graphml'
    print('Loading driving graph; version 1 matrices will not be overwritten',flush=True)
    graph=nx.read_graphml(graphfile)
    road,ds,ss,qa,meta=route(graph,d,s)
    np.savez_compressed(dest/'routing_v2.npz',road_seconds=road,demand_snap_m=ds,site_snap_m=ss,
        cell_ids=d.cell_id.to_numpy(),site_ids=s.site_id.to_numpy(),demand_sha256=digest(d,'cell_id'),
        sites_sha256=digest(s,'site_id'),road_sha256=sha(graphfile),version=VERSION)
    qa['kind']=['demand']*len(d)+['site']*len(s)
    qa['id']=list(d.cell_id.astype(str))+list(s.site_id.astype(str))
    qa.to_csv(dest/'attachment_qa.csv',index=False)
    meta.update(version=VERSION,max_snap_m=1000,connector_kph=5,road_sha256=sha(graphfile),
        rejected_demand=int((ds>1000).sum()),rejected_sites=int((ss>1000).sum()),
        assumptions=['Closest non-self-loop physical road segment; exact-distance ties resolved by stable group order.',
            'Parallel/reverse roads with identical geometry and endpoint IDs split together; direction and cost preserved.',
            'Partial road costs proportional to projected geometric length within each original edge.',
            'Off-network connector is an unverified straight line at 5 km/h; barrier/entrance legality NOT established.',
            'Single nearest physical segment only; alternatives within nearby parallel streets not assumed interchangeable.',
            'Country clipping, uncalibrated speeds and unverified facility coordinates inherited from v1.'])
    write_json(dest/'routing_meta.json',meta); return meta

def load(root):
    d,s,f=tables(root)
    with np.load(Path(root)/'expansion/routing_v2.npz',allow_pickle=False) as z:
        if str(z['version'])!=VERSION: raise ValueError('Routing version changed')
        for field,g,key in [('demand_sha256',d,'cell_id'),('sites_sha256',s,'site_id')]:
            if str(z[field])!=digest(g,key): raise ValueError('Stale routing geometry')
        if not np.array_equal(z['cell_ids'],d.cell_id) or not np.array_equal(z['site_ids'],s.site_id): raise ValueError('Routing ID order mismatch')
        road=z['road_seconds'].copy(); ds=z['demand_snap_m'].copy(); ss=z['site_snap_m'].copy()
    if road.shape!=(len(d),len(s)) or np.isnan(road).any() or (road<0).any(): raise ValueError('Invalid road matrix')
    connector=(ds[:,None]+ss[None,:])/(5000/60)
    return d,s,f,road,connector,ds,ss
