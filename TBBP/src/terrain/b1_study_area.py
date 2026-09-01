"""
Task B1 — Build the study area
Owner: Person B

Reads:  raw/pak_admin3.geojson        (UN OCHA COD-AB Pakistan, admin level 3)
        raw/osm_tehsils/*.geojson     (OSM boundary relations, Nominatim)
Writes: processed/study_area.gpkg

Run:    python -m src.terrain.b1_study_area

DECISION (logged in notes/decisions.md):
Punjab split Lahore district into five new tehsils in August 2024. Neither
GADM nor the UN OCHA COD-AB boundary set has caught up — both still show only
the old "Lahore City" / "Lahore Cantt" split, so "Model Town" and "Raiwind"
do not exist as polygons in either source. OpenStreetMap's community-mapped
administrative relations already have both (checked by hand against their
bounding boxes). So this task mixes two sources:
  - Model Town, Raiwind      -> OSM boundary relations (post-2024, Lahore)
  - Kot Radha Kishan, Pattoki, Kasur -> OCHA COD-AB admin3 (Kasur district,
    unaffected by the reform)
"""

import geopandas as gpd
import pandas as pd

from src import config as C
from src.common import io

OCHA_ADMIN3 = C.RAW / "pak_admin3.geojson"
OSM_DIR = C.RAW / "osm_tehsils"

# OCHA's admin3 names don't always match our config spelling exactly.
OCHA_NAME_MAP = {
    "Kot Radha Kishen": "Kot Radha Kishan",
    "Pattoki": "Pattoki",
    "Kasur": "Kasur",
}

# tehsil name -> (osm geojson filename, district)
OSM_TEHSILS = {
    "Model Town": ("model_town.geojson", "Lahore"),
    "Raiwind": ("raiwind.geojson", "Lahore"),
}


def _load_ocha_tehsils() -> gpd.GeoDataFrame:
    g = gpd.read_file(OCHA_ADMIN3)
    g = g[(g["adm2_name"] == "Kasur") & (g["adm3_name"].isin(OCHA_NAME_MAP))].copy()
    g["tehsil"] = g["adm3_name"].map(OCHA_NAME_MAP)
    g["district"] = g["adm2_name"]
    g["source"] = "ocha_cod_ab"
    return g[["tehsil", "district", "source", "geometry"]]


def _load_osm_tehsils() -> gpd.GeoDataFrame:
    rows = []
    for tehsil, (fname, district) in OSM_TEHSILS.items():
        g = gpd.read_file(OSM_DIR / fname)
        g = g.iloc[[0]].copy()  # Nominatim returns one best match
        g["tehsil"] = tehsil
        g["district"] = district
        g["source"] = "osm_relation"
        rows.append(g[["tehsil", "district", "source", "geometry"]])
    return pd.concat(rows, ignore_index=True)


def main() -> None:
    ocha = _load_ocha_tehsils()
    osm = _load_osm_tehsils()
    tehsils = pd.concat([ocha, osm], ignore_index=True)
    tehsils = gpd.GeoDataFrame(tehsils, geometry="geometry", crs="EPSG:4326")

    found = set(tehsils["tehsil"])
    missing = set(C.TEHSILS) - found
    if missing:
        raise ValueError(f"missing tehsils, check spelling/source: {missing}")

    # Dissolve to a single polygon — this is what everything downstream clips to.
    area = gpd.GeoDataFrame(
        geometry=[tehsils.union_all()], crs="EPSG:4326"
    )

    area_metric = io.to_metric(area)
    area_metric["geometry"] = area_metric.buffer(C.BUFFER_KM * 1000)
    area_buffered = io.to_latlon(area_metric)

    io.save(tehsils, C.PROCESSED / "study_area.gpkg", layer="tehsils")
    io.save(area, C.PROCESSED / "study_area.gpkg", layer="area")
    io.save(area_buffered, C.PROCESSED / "study_area.gpkg", layer="area_buffered")


if __name__ == "__main__":
    main()
