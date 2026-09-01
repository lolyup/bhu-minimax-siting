"""
Task B7 — Test how well each tehsil is mapped
Owner: Person B

Reads:  processed/roads.graphml, interim/builtup.tif,
        processed/study_area.gpkg (layer "tehsils")
Writes: processed/osm_density.csv, figures/b7_osm_density.png

Run:    python -m src.terrain.b7_osm_density

Road length per built-up km2, per tehsil. If a rural tehsil comes out
drastically below Model Town, its roads are under-mapped and travel times
there will be too long — you would report a mapping gap as an access gap.
"""

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import osmnx as ox
import pandas as pd
import rasterio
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
            out_image, _ = mask(src, geom_native.geometry, crop=True, filled=True, nodata=0)
        except ValueError:
            return 0.0  # tehsil doesn't overlap the raster at all
    pixel_km2 = (BUILTUP_PIXEL_M ** 2) / 1e6
    return float((out_image == 1).sum() * pixel_km2)


def main() -> None:
    tehsils = gpd.read_file(C.PROCESSED / "study_area.gpkg", layer="tehsils")

    G = ox.load_graphml(ROADS_GRAPH)
    edges = ox.graph_to_gdfs(G, nodes=False).to_crs(C.CRS_METRIC)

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
    ax.set_title("B7 — road density by tehsil (lower = possibly under-mapped)")
    ax.legend()
    plt.xticks(rotation=20, ha="right")
    fig.tight_layout()
    out_fig = C.FIGURES / "b7_osm_density.png"
    fig.savefig(out_fig, dpi=110)

    print(f"wrote {out_csv} and {out_fig}")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
