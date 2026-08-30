"""
Task B4 — Get the wealth layer
Owner: Person B

Reads:  Meta Relative Wealth Index (HDX)
Writes: interim/rwi.gpkg

Run:    python -m src.terrain/b4_wealth
"""

from src import config as C
from src.common import io


def main() -> None:
    # Clip RWI to the study area. It is coarse (~2.4 km) and that is fine —
    # we only need it to RANK areas, not to measure them.
    raise NotImplementedError("B4 not written yet")


if __name__ == "__main__":
    main()
