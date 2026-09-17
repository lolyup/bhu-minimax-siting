"""
Task B4 — Get the wealth layer
Owner: Person B

Reads:  raw/ind_pak_relative_wealth_index.csv  (Meta RWI, via HDX)
        processed/study_area.gpkg  (layer "area_buffered", from B1)
Writes: interim/rwi.gpkg  — one point per ~2.4km tile, columns: rwi, error

Run:    python -m src.terrain.b4_wealth

Each point is a Bing-tile centroid at zoom 14 (~2.4km squares), not a
precise location — higher `rwi` = relatively wealthier, lower = poorer,
within-country only. It's a rank, not a currency figure. We only need it
to sort areas into terciles later (task B5), so the coarseness is fine.
"""

import geopandas as gpd
import pandas as pd

from src import config as C

RWI_CSV = C.RAW / "ind_pak_relative_wealth_index.csv"


def main() -> None:
    area = gpd.read_file(C.PROCESSED / "study_area.gpkg", layer="area_buffered")

    df = pd.read_csv(RWI_CSV)
    points = gpd.GeoDataFrame(
        df[["rwi", "error"]],
        geometry=gpd.points_from_xy(df["longitude"], df["latitude"]),
        crs="EPSG:4326",
    )

    clipped = gpd.clip(points, area)
    country=gpd.read_file(C.RAW/'pak_admin0.geojson').to_crs(C.CRS_LATLON)
    clipped=gpd.clip(clipped,country)

    out_path = C.INTERIM / "rwi.gpkg"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    clipped.to_file(out_path, layer="rwi", driver="GPKG")

    print(f"wrote {out_path}  ({len(clipped)} points, rwi range "
          f"{clipped['rwi'].min():.2f} to {clipped['rwi'].max():.2f})")


if __name__ == "__main__":
    main()
