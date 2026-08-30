"""
Task B7 — Test how well each tehsil is mapped
Owner: Person B

Reads:  roads.graphml, builtup.tif
Writes: processed/osm_density.csv

Run:    python -m src.terrain/b7_osm_density
"""

from src import config as C
from src.common import io


def main() -> None:
    # Road length per built-up km2, per tehsil. If a rural tehsil comes out
    # drastically below Model Town, its roads are under-mapped and travel
    # times there will be too long — you would report a mapping gap as an
    # access gap.
    #
    # DECISION POINT. Three honest options: drop it and swap in a fallback;
    # spend a day adding roads to OSM yourself; or keep it and state that its
    # gap is an upper bound. Write which one you chose in notes/decisions.md.
    raise NotImplementedError("B7 not written yet")


if __name__ == "__main__":
    main()
