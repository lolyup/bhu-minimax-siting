"""
Task B2 — Get the population grid
Owner: Person B

Reads:  WorldPop 100m Pakistan
Writes: interim/pop.tif

Run:    python -m src.terrain/b2_population
"""

from src import config as C
from src.common import io


def main() -> None:
    # Clip WorldPop to the buffered area. Grab an earlier year too if you
    # want the change-over-time angle — but compare on OUR fixed grid, never
    # on tehsil units (boundaries were redrawn in August 2024).
    raise NotImplementedError("B2 not written yet")


if __name__ == "__main__":
    main()
