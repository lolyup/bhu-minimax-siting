"""
Task B3 — Make the built-up mask
Owner: Person B

Reads:  ESA WorldCover
Writes: interim/builtup.tif

Run:    python -m src.terrain/b3_builtup
"""

from src import config as C
from src.common import io


def main() -> None:
    # Reduce WorldCover to a yes/no built-up layer, clipped to the area.
    # Used so the optimiser cannot place clinics in rivers or crop fields.
    raise NotImplementedError("B3 not written yet")


if __name__ == "__main__":
    main()
