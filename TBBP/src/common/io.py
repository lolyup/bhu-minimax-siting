"""
Shared helpers. Both people import from here so neither reinvents them.

Owner: written together on Day 0, changed only when you are both looking.
"""

import numpy as np
import geopandas as gpd

from src import config as C


# --------------------------------------------------------------------------
# Coordinate reference systems
# --------------------------------------------------------------------------

def to_metric(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Reproject to metres (UTM 43N). Use before any distance or buffer."""
    return gdf.to_crs(C.CRS_METRIC)


def to_latlon(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Reproject back to latitude/longitude. Use before saving or mapping."""
    return gdf.to_crs(C.CRS_LATLON)


def assert_crs(gdf: gpd.GeoDataFrame, expected: str, name: str = "layer") -> None:
    """Fail loudly instead of silently producing nonsense."""
    actual = None if gdf.crs is None else gdf.crs.to_string()
    if actual != expected:
        raise ValueError(
            f"{name} is in {actual}, expected {expected}. "
            "Reproject with to_metric() or to_latlon() before continuing."
        )


# --------------------------------------------------------------------------
# Reading and writing
# --------------------------------------------------------------------------

def save(gdf: gpd.GeoDataFrame, path, layer: str = "data") -> None:
    """Save a GeoPackage, always in lat/lon so files are interchangeable."""
    path.parent.mkdir(parents=True, exist_ok=True)
    to_latlon(gdf).to_file(path, layer=layer, driver="GPKG")
    print(f"wrote {path}  ({len(gdf)} rows)")


def load(path, layer: str | None = None) -> gpd.GeoDataFrame:
    gdf = gpd.read_file(path, layer=layer)
    assert_crs(gdf, C.CRS_LATLON, path.name)
    return gdf


def save_matrix(path, matrix: np.ndarray, **meta) -> None:
    """Travel-time matrices are large — store compressed, with their labels."""
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, matrix=matrix, **meta)
    print(f"wrote {path}  shape={matrix.shape}")


def load_matrix(path):
    d = np.load(path, allow_pickle=True)
    return d["matrix"], {k: d[k] for k in d.files if k != "matrix"}


# --------------------------------------------------------------------------
# The one calculation both halves need
# --------------------------------------------------------------------------

def coverage(travel_times: np.ndarray, population: np.ndarray,
             open_idx, threshold_min: float | None = None) -> float:
    """
    Share of population within `threshold_min` of any open facility.

    travel_times : (n_demand, n_sites) minutes
    population   : (n_demand,) people per demand cell
    open_idx     : indices of the columns that are open
    """
    thr = C.THRESHOLD_MIN if threshold_min is None else threshold_min
    best = travel_times[:, list(open_idx)].min(axis=1)
    return float(population[best <= thr].sum() / population.sum())
