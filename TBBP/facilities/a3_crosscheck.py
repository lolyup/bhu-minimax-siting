"""
Task A3 — Cross-check against a second source
Owner: Person A

Reads:  interim/bhu_geocoded.csv
Writes: interim/bhu_matched.csv

Run:    python -m src.facilities/a3_crosscheck
"""

from src import config as C
from src.common import io


def main() -> None:
    # 1. Overpass query: amenity in (clinic, doctors, hospital) inside the
    #    buffered study area.
    # 2. Match to the official list by distance (<300 m) and fuzzy name.
    # 3. Flag: matched / official-only / osm-only. All three are informative.
    raise NotImplementedError("A3 not written yet")


if __name__ == "__main__":
    main()
