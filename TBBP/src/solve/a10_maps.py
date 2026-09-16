"""A10: identical-scale static maps; no online tiles or external assets."""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src import config as C
from src.solve.a_runtime import parser,inputs,covered,read_layer

def inventory_map(root):
    import pandas as pd
    import geopandas as gpd
    df=pd.read_csv(root/'interim/bhu_geocoded.csv')
    df=df[df.geocode_conf.ne('failed')].copy()
    g=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.lon,df.lat),crs=4326).to_crs(32643)
    fig,ax=plt.subplots(figsize=(9,7))
    for district,color in [('Lahore','#287e8d'),('Kasur','#c25b2c')]:
        part=g[g.district.eq(district)]
        if len(part): part.plot(ax=ax,color=color,markersize=30,label=f'{district} ({len(part)})',alpha=.8)
    ax.set_title('Official BHU coordinates — location review pending',loc='left',fontweight='bold')
    ax.set_xlabel('Easting (metres, UTM 43N)'); ax.set_ylabel('Northing (metres, UTM 43N)')
    ax.ticklabel_format(style='plain',axis='both'); ax.legend(); ax.grid(alpha=.18); ax.set_aspect('equal')
    fig.text(.04,.01,'Source: Punjab Health Department BHU directory. District-wide points; not the final corridor inventory.',fontsize=9)
    dest=root/'person_a/site'; dest.mkdir(parents=True,exist_ok=True)
    fig.savefig(dest/'inventory.svg',bbox_inches='tight'); fig.savefig(dest/'inventory.png',dpi=140,bbox_inches='tight'); plt.close(fig)
    return dest/'inventory.png'

def run(root,threshold=C.THRESHOLD_MIN):
    d,s,f,tt,actual,k,fixed=inputs(root)
    area=read_layer(root,'study_area.gpkg','area',[]).to_crs(32643)
    dm=d.to_crs(32643); sm=s.to_crs(32643); fm=f.to_crs(32643)
    ex=json.loads((root/'processed/solution_exact.json').read_text())
    if ex['threshold_min']!=threshold: raise ValueError('Map threshold disagrees with solve')
    actual_hit=covered(actual,list(range(len(f))),threshold); best_hit=covered(tt,ex['selected'],threshold)
    dest=root/'figures/person_a'; dest.mkdir(parents=True,exist_ok=True)
    limits=area.total_bounds; pad=max(limits[2]-limits[0],limits[3]-limits[1])*.035
    def base(ax,title):
        area.boundary.plot(ax=ax,color='#788898',linewidth=.7)
        ax.set(xlim=(limits[0]-pad,limits[2]+pad),ylim=(limits[1]-pad,limits[3]+pad),title=title)
        ax.set_aspect('equal'); ax.set_axis_off()
    def finish(fig,name):
        fig.text(.02,.01,f'Modelled driving + snap connectors | {threshold:g} min | UTM 43N | Data: OSM contributors / project inputs',fontsize=8)
        fig.savefig(dest/f'{name}.svg',bbox_inches='tight'); fig.savefig(dest/f'{name}.png',dpi=160,bbox_inches='tight'); plt.close(fig)
    with plt.rc_context({'font.family':'DejaVu Sans','figure.facecolor':'white','axes.titleweight':'bold'}):
        for name,title,mask,pts in [('actual','Existing clinics',actual_hit,fm),('optimal','Best modelled placement',best_hit,sm.iloc[ex['selected']])]:
            fig,ax=plt.subplots(figsize=(8,7)); base(ax,title)
            if (~mask).any(): dm[~mask].plot(ax=ax,color='#ced6dc',markersize=5,label='Outside threshold')
            if mask.any(): dm[mask].plot(ax=ax,color='#287e8d',markersize=5,label='Covered demand')
            if len(pts): pts.plot(ax=ax,color='#c25b2c',marker='^',markersize=30,label='Facility')
            ax.legend(loc='lower right',fontsize=8); finish(fig,name)
        fig,ax=plt.subplots(figsize=(8,7)); base(ax,'Population currently outside the threshold')
        if (~actual_hit).any():
            dm[~actual_hit].plot(ax=ax,column='pop',cmap='YlOrRd',markersize=15,legend=True)
        else: ax.text(.5,.5,'All retained demand covered',transform=ax.transAxes,ha='center')
        finish(fig,'uncovered')
        results=json.loads((root/'processed/solutions_by_objective.json').read_text())
        fig,axes=plt.subplots(1,3,figsize=(15,6))
        for ax,objective in zip(axes,['population','poorest','road_access']):
            base(ax,objective.replace('_',' ').title()); result=results[objective]
            if result['status']=='UNAVAILABLE': ax.text(.5,.5,'Required input unavailable',transform=ax.transAxes,ha='center')
            elif result['selected']: sm.iloc[result['selected']].plot(ax=ax,color='#287e8d',marker='^',markersize=20)
        finish(fig,'objectives')
    return dest

def main():
    p=parser(__doc__); p.add_argument('--inventory-only',action='store_true')
    a=p.parse_args(); inventory_map(a.root) if a.inventory_only else run(a.root,a.threshold_min)
if __name__=='__main__': main()
