"""
Task B5 — Build the demand grid
Owner: Person B

Reads:  interim/pop.tif, interim/builtup.tif, interim/rwi.gpkg
        processed/study_area.gpkg  (layers "area", "tehsils")
Writes: processed/demand.gpkg  — schema: notes/SCHEMA.md

Run:    python -m src.terrain.b5_demand_grid

Method: warp pop.tif and builtup.tif onto a common C.GRID_M metric grid in
one pass, using Resampling.sum for population (it's a count — summing
100m pixels into one 500m cell is the correct way to combine it) and
Resampling.average for the built-up mask (0/1 pixels -> the mean IS the
built-up fraction). Geographic source pixels do not divide exactly into
the metric grid: resampling and centroid boundary inclusion introduce
edge effects. Record the retained denominator; do not claim exact conservation.

Wealth (rwi) is assigned by nearest RWI point (they're ~2.4km apart, far
coarser than our 500m grid, so "nearest" is honestly what "attach wealth"
means here — this cannot resolve differences between neighbouring cells).
rwi_tercile uses cell-count quantile cutpoints (not population-weighted).
Equal RWI values remain together, so ties make group sizes unequal.
"""

import geopandas as gpd
import numpy as np
import pandas as pd
import json
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import calculate_default_transform, reproject
from scipy.spatial import cKDTree

from src import config as C

POP_RASTER = C.INTERIM / "pop.tif"
BUILTUP_RASTER = C.INTERIM / "builtup.tif"
RWI_POINTS = C.INTERIM / "rwi.gpkg"


def _warp_to_grid(src_path, resampling, area_metric):
    """Reproject a raster onto a clean C.GRID_M grid over the study area."""
    left, bottom, right, top = area_metric.total_bounds
    # snap the origin to a clean multiple of the grid size
    left = np.floor(left / C.GRID_M) * C.GRID_M
    top = np.ceil(top / C.GRID_M) * C.GRID_M
    width = int(np.ceil((right - left) / C.GRID_M))
    height = int(np.ceil((top - bottom) / C.GRID_M))
    dst_transform = rasterio.transform.from_origin(left, top, C.GRID_M, C.GRID_M)

    with rasterio.open(src_path) as src:
        dst = np.zeros((height, width), dtype="float32")
        reproject(
            source=rasterio.band(src, 1),
            destination=dst,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=dst_transform,
            dst_crs=C.CRS_METRIC,
            resampling=resampling,
        )
    return dst, dst_transform


def main() -> None:
    area = gpd.read_file(C.PROCESSED / "study_area.gpkg", layer="area")
    tehsils = gpd.read_file(C.PROCESSED / "study_area.gpkg", layer="tehsils")
    area_metric = area.to_crs(C.CRS_METRIC)

    pop_grid, transform = _warp_to_grid(POP_RASTER, Resampling.sum, area_metric)
    builtup_grid, _ = _warp_to_grid(BUILTUP_RASTER, Resampling.average, area_metric)

    height, width = pop_grid.shape
    rows, cols = np.mgrid[0:height, 0:width]
    xs, ys = rasterio.transform.xy(transform, rows.ravel(), cols.ravel(), offset="center")

    cells = gpd.GeoDataFrame(
        {
            "pop": pop_grid.ravel(),
            "pop_prev": np.nan,
            "builtup_frac": builtup_grid.ravel(),
        },
        geometry=gpd.points_from_xy(xs, ys),
        crs=C.CRS_METRIC,
    )

    # keep only cells that (a) have enough people and (b) sit inside the
    # actual study area (the grid rectangle is bigger than the polygon)
    area_union = area_metric.union_all()
    inside=cells.within(area_union)
    grid_inside_total=float(cells.loc[inside,'pop'].sum())
    excluded_low_population=float(cells.loc[inside & (cells['pop']<C.MIN_POP_PER_CELL),'pop'].sum())
    cells = cells[cells["pop"] >= C.MIN_POP_PER_CELL]
    cells = cells[cells.within(area_union)].reset_index(drop=True)

    # nearest RWI point, in metres, since RWI points are far coarser than
    # the 500m grid — this is a lookup, not an interpolation
    rwi = gpd.read_file(RWI_POINTS).to_crs(C.CRS_METRIC)
    tree = cKDTree(np.c_[rwi.geometry.x, rwi.geometry.y])
    _, nearest_idx = tree.query(np.c_[cells.geometry.x, cells.geometry.y])
    cells["rwi"] = rwi["rwi"].values[nearest_idx]
    # Keep equal wealth values together: ties may produce unequal-sized groups.
    cuts = cells['rwi'].quantile([1/3,2/3]).to_numpy()
    cells['rwi_tercile'] = np.searchsorted(cuts,cells['rwi'].to_numpy(),side='left') + 1

    # which tehsil each cell centre falls in
    cells_latlon = cells.to_crs(C.CRS_LATLON)
    joined = gpd.sjoin(
        cells_latlon, tehsils[["tehsil", "geometry"]], how="left", predicate="within"
    )
    # sjoin can return >1 match per cell if source tehsil polygons overlap
    # by a sliver (expected here — B1 mixed two boundary sources); keep
    # the first match, which is enough since this is only used for
    # by-tehsil reporting, not the coverage math itself.
    joined = joined[~joined.index.duplicated(keep="first")]
    cells_latlon["tehsil"] = joined["tehsil"]
    if cells_latlon.tehsil.isna().any(): raise ValueError('Demand cells lack tehsil membership')

    cells_latlon = cells_latlon.reset_index(drop=True)
    cells_latlon.insert(0, "cell_id", range(len(cells_latlon)))

    out_path = C.PROCESSED / "demand.gpkg"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cells_latlon[
        ["cell_id", "pop", "pop_prev", "builtup_frac", "rwi", "rwi_tercile", "tehsil", "geometry"]
    ].to_file(out_path, layer="demand", driver="GPKG")

    print(f"wrote {out_path}  ({len(cells_latlon)} cells, total pop = {cells_latlon['pop'].sum():,.0f})")
    print(cells_latlon["tehsil"].value_counts(dropna=False))
    (C.PROCESSED/'demand.meta.json').write_text(json.dumps(dict(grid_m=C.GRID_M,
        population_year=2020,builtup_year=2021,retained_population=float(cells_latlon['pop'].sum()),
        centroid_inside_grid_population=grid_inside_total,excluded_low_population=excluded_low_population,
        rwi_tercile_cutpoints=cuts.tolist(),method='GDAL sum resampling onto metric grid; centroid boundary assignment',
        warning='Reprojection is not mathematically exact aggregation; boundary-cell inclusion uses centroids. Wealth ties remain together.'),indent=2),encoding='utf-8')


if __name__ == "__main__":
    main()
