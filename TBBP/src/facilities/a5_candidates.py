"""A5: fixed metric grid on observed built-up pixels, plus every actual clinic."""
import numpy as np
import geopandas as gpd
import pandas as pd
import rasterio
from shapely.geometry import Point
from src import config as C
from src.solve.a_runtime import parser,read_layer,save_layer,write_json

def generate(area,facilities,raster_path,grid_m=500):
    if not np.isfinite(grid_m) or grid_m<=0: raise ValueError('Invalid grid spacing')
    polygon=area.to_crs(32643).union_all(); left,bottom,right,top=polygon.bounds
    points=[Point(x,y) for x in np.arange(np.floor(left/grid_m)*grid_m,right,grid_m)
            for y in np.arange(np.floor(bottom/grid_m)*grid_m,top,grid_m) if polygon.covers(Point(x,y))]
    grid=gpd.GeoDataFrame(geometry=points,crs=32643)
    with rasterio.open(raster_path) as src:
        if src.crs is None: raise ValueError('Built-up raster CRS missing')
        coords=grid.to_crs(src.crs)
        values=list(src.sample([(p.x,p.y) for p in coords.geometry],masked=True))
        # B3 contract is a binary mask, NOT raw ESA WorldCover classes.
        data=np.array([float(v[0]) if not np.ma.is_masked(v[0]) else np.nan for v in values])
        if not np.isin(data[np.isfinite(data)],[0,1]).all(): raise ValueError('Expected binary built-up raster (0/1)')
        grid=grid[data==1].to_crs(4326)
    # Projection round trips can nudge boundary points out of the stored polygon.
    stored_area=area.to_crs(4326).union_all()
    grid=grid[grid.geometry.map(stored_area.covers)].copy()
    ex=facilities[['fac_id','geometry']].copy(); ex['is_existing']=True
    exkeys=set(ex.to_crs(32643).geometry.map(lambda p:(round(p.x,3),round(p.y,3))))
    grid=grid[~grid.to_crs(32643).geometry.map(lambda p:(round(p.x,3),round(p.y,3))).isin(exkeys)]
    grid['is_existing']=False; grid['fac_id']=''
    sites=gpd.GeoDataFrame(pd.concat([ex,grid],ignore_index=True),crs=4326)
    sites['site_id']=np.arange(len(sites),dtype=int)
    return sites[['site_id','is_existing','fac_id','geometry']]

def run(root,grid_m=500):
    area=read_layer(root,'study_area.gpkg','area',[])
    f=read_layer(root,'facilities.gpkg','facilities',['fac_id'])
    sites=generate(area,f,root/'interim/builtup.tif',grid_m)
    save_layer(sites,root/'processed/candidates.gpkg','candidates')
    write_json(root/'processed/candidates.meta.json',dict(grid_m=grid_m,existing=len(f),candidates=len(sites),
        rule='Binary built-up value at grid point; land ownership and capacity not established'))
    return sites

def main():
    p=parser(__doc__); p.add_argument('--grid-m',type=float,default=C.GRID_M)
    a=p.parse_args(); run(a.root,a.grid_m)
if __name__=='__main__': main()
