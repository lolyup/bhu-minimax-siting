"""
Task B1 — Build the study area
Owner: Person B

Reads:  GADM / HDX boundaries
Writes: processed/study_area.gpkg

Run:    python -m src.terrain/b1_study_area
"""

from src import config as C
from src.common import io


def main() -> None:
    # 1. Download admin boundaries; keep the five tehsils in C.TEHSILS.
    #    Check the spelling in the file matches — it often will not.
    # 2. Dissolve into one polygon.
    # 3. Buffer by C.BUFFER_KM (in CRS_METRIC) for the facility catchment.
    # 4. Save both layers: "area" and "area_buffered".
    raise NotImplementedError("B1 not written yet")


if __name__ == "__main__":
    main()
