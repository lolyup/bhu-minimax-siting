"""
Task A5 — Generate candidate sites
Owner: Person A

Reads:  processed/study_area.gpkg, interim/builtup.tif
Writes: processed/candidates.gpkg

Run:    python -m src.facilities/a5_candidates
"""

from src import config as C
from src.common import io


def main() -> None:
    # 1. Point every C.GRID_M metres across the study area (work in CRS_METRIC).
    # 2. Keep only points on built-up land.
    # 3. APPEND the real facility locations — the optimiser must be able to
    #    choose what actually exists, or the comparison is unfair.
    raise NotImplementedError("A5 not written yet")


if __name__ == "__main__":
    main()
