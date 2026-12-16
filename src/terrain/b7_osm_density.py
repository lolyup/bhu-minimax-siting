"""
Task B7 — Test how well each tehsil is mapped
Owner: Person B

Reads:  processed/roads.graphml, interim/builtup.tif,
        processed/study_area.gpkg (layer "tehsils")
Writes: processed/osm_density.csv, figures/b7_osm_density.png

Run:    python -m src.terrain.b7_osm_density

Road length per built-up km2, per tehsil. This is a screening indicator only:
urban form and actual road provision also affect it. A low ratio does not
establish missing roads; missing links can inflate time or disconnect trips.
"""

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import osmnx as ox
import pandas as pd
import rasterio
from pyproj import Geod
from rasterio.mask import mask

from src import config as C

ROADS_GRAPH = C.PROCESSED / "roads.graphml"
BUILTUP_RASTER = C.INTERIM / "builtup.tif"
BUILTUP_PIXEL_M = 10  # native ESA WorldCover resolution (see B3) — the
                       # raster's own .res is in degrees since its CRS is
                       # EPSG:4326, so degrees^2 is not usable as an area


def _builtup_km2(tehsil_geom_latlon) -> float:
    with rasterio.open(BUILTUP_RASTER) as src:
        geom_native = gpd.GeoSeries([tehsil_geom_latlon], crs=C.CRS_LATLON).to_crs(src.crs)
        try:
            out_image, transform = mask(src, geom_native.geometry, crop=True, filled=True, nodata=0)
        except ValueError:
            return 0.0  # tehsil doesn't overlap the raster at all
        geographic=src.crs.is_geographic
    if geographic:
        geod=Geod(ellps='WGS84'); total=0.
        for row,count in enumerate((out_image[0]==1).sum(axis=1)):
            if count:
                p=[transform*(x,y) for x,y in [(0,row),(1,row),(1,row+1),(0,row+1)]]
                area,_=geod.polygon_area_perimeter([v[0] for v in p],[v[1] for v in p])
                total+=abs(area)*int(count)
        return total/1e6
    return float((out_image==1).sum()*abs(transform.a*transform.e-transform.b*transform.d)/1e6)


def main() -> None:
    tehsils = gpd.read_file(C.PROCESSED / "study_area.gpkg", layer="tehsils")

    G = ox.load_graphml(ROADS_GRAPH)
    edges = ox.graph_to_gdfs(G, nodes=False).to_crs(C.CRS_METRIC)
    # Opposite directed edges often describe the same physical carriageway.
    edges=edges.assign(_shape=edges.geometry.normalize().to_wkb()).drop_duplicates('_shape')

    rows = []
    for _, row in tehsils.iterrows():
        tehsil_metric = gpd.GeoSeries([row.geometry], crs=C.CRS_LATLON).to_crs(C.CRS_METRIC).iloc[0]
        clipped = edges.clip(tehsil_metric)
        road_km = clipped.geometry.length.sum() / 1000

        builtup_km2 = _builtup_km2(row.geometry)
        km_per_km2 = road_km / builtup_km2 if builtup_km2 > 0 else np.nan

        rows.append({
            "tehsil": row["tehsil"],
            "road_km": road_km,
            "builtup_km2": builtup_km2,
            "km_per_km2": km_per_km2,
        })

    df = pd.DataFrame(rows)
    model_town_density = df.loc[df["tehsil"] == "Model Town", "km_per_km2"].iloc[0]
    df["ratio_to_model_town"] = df["km_per_km2"] / model_town_density

    out_csv = C.PROCESSED / "osm_density.csv"
    df.to_csv(out_csv, index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    order = df.sort_values("km_per_km2", ascending=False)
    ax.bar(order["tehsil"], order["km_per_km2"], color="steelblue")
    ax.axhline(model_town_density, color="red", linestyle="--", linewidth=1, label="Model Town (baseline)")
    ax.set_ylabel("road km per built-up km2")
    ax.set_title("B7 — physical road density (screening indicator only)")
    ax.legend()
    plt.xticks(rotation=20, ha="right")
    fig.tight_layout()
    out_fig = C.FIGURES / "b7_osm_density.png"
    fig.savefig(out_fig, dpi=110)

    print(f"wrote {out_csv} and {out_fig}")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
