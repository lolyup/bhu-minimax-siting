"""
Task B3 — Make the built-up mask
Owner: Person B

Reads:  raw/ESA_WorldCover_10m_2021_v200_N30E072_Map.tif
        processed/study_area.gpkg  (layer "area_buffered", from B1)
Writes: interim/builtup.tif  — 10m, 1 = built-up, 0 = everything else

Run:    python -m src.terrain.b3_builtup

WorldCover's land-cover codes (only 50 counts as "built-up" here):
  10 tree cover   20 shrubland   30 grassland   40 cropland   50 built-up
  60 bare/sparse  70 snow/ice    80 water        90 wetland    95 mangroves
  100 moss/lichen
"""

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask

from src import config as C

WORLDCOVER_RASTER = C.RAW / "ESA_WorldCover_10m_2021_v200_N30E072_Map.tif"
BUILTUP_CODE = 50


def main() -> None:
    area = gpd.read_file(C.PROCESSED / "study_area.gpkg", layer="area_buffered")

    with rasterio.open(WORLDCOVER_RASTER) as src:
        area_native = area.to_crs(src.crs)
        out_image, out_transform = mask(
            src, area_native.geometry, crop=True, filled=True, nodata=0
        )
        out_meta = src.meta.copy()

    builtup = (out_image == BUILTUP_CODE).astype("uint8")
    out_meta.update(
        {
            "height": builtup.shape[1],
            "width": builtup.shape[2],
            "transform": out_transform,
            "dtype": "uint8",
            "nodata": 255,
            "count": 1,
        }
    )

    out_path = C.INTERIM / "builtup.tif"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(out_path, "w", **out_meta) as dst:
        dst.write(builtup)

    total = builtup.size
    built = int(builtup.sum())
    print(f"wrote {out_path}  shape={builtup.shape}  built-up = {built:,}/{total:,} cells ({100*built/total:.1f}%)")


if __name__ == "__main__":
    main()
