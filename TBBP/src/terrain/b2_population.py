"""
Task B2 — Get the population grid
Owner: Person B

Reads:  raw/pak_ppp_2020_UNadj_constrained.tif  (WorldPop, 100m, Pakistan)
        processed/study_area.gpkg  (layer "area_buffered", from B1)
Writes: interim/pop.tif

Run:    python -m src.terrain.b2_population

DECISION: used WorldPop's "constrained, UN-adjusted" 2020 raster, not the
plain "unconstrained" version. Constrained means WorldPop already zeroes out
cells that satellite imagery shows aren't built up — so it won't scatter
imaginary people across Raiwind's farmland the way the unconstrained version
does. UN-adjusted means the country total is rescaled to match UN population
estimates rather than the raw census extrapolation. This matches what the
README's data-sources table already specified.
"""

import geopandas as gpd
import rasterio
from rasterio.mask import mask

from src import config as C

WORLDPOP_RASTER = C.RAW / "pak_ppp_2020_UNadj_constrained.tif"


def main() -> None:
    area = gpd.read_file(C.PROCESSED / "study_area.gpkg", layer="area_buffered")

    with rasterio.open(WORLDPOP_RASTER) as src:
        area_native = area.to_crs(src.crs)
        out_image, out_transform = mask(
            src, area_native.geometry, crop=True, filled=True, nodata=0
        )
        out_meta = src.meta.copy()
        out_meta.update(
            {
                "height": out_image.shape[1],
                "width": out_image.shape[2],
                "transform": out_transform,
                "nodata": 0,
            }
        )

    out_path = C.INTERIM / "pop.tif"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(out_path, "w", **out_meta) as dst:
        dst.write(out_image)

    total_pop = float(out_image[out_image > 0].sum())
    print(f"wrote {out_path}  shape={out_image.shape}  total pop in buffer ~= {total_pop:,.0f}")


if __name__ == "__main__":
    main()
