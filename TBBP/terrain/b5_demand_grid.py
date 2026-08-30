"""
Task B5 — Build the demand grid
Owner: Person B

Reads:  interim/pop.tif, builtup.tif, rwi.gpkg
Writes: processed/demand.gpkg

Run:    python -m src.terrain/b5_demand_grid
"""

from src import config as C
from src.common import io


def main() -> None:
    # 1. Lay a C.GRID_M grid over the study area.
    # 2. Sum population per cell; attach built-up share and wealth score.
    # 3. Drop cells below C.MIN_POP_PER_CELL.
    # 4. This is the most important file Person B produces — everything
    #    downstream reads it. Match notes/SCHEMA.md exactly.
    raise NotImplementedError("B5 not written yet")


if __name__ == "__main__":
    main()
