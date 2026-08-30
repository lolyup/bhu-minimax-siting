"""
Task B8 — Work out which goal reality resembles
Owner: Person B

Reads:  solutions_by_objective.gpkg, facilities.gpkg
Writes: processed/objective_fit.csv

Run:    python -m src.evaluate/b8_objective_fit
"""

from src import config as C
from src.common import io


def main() -> None:
    # Two measures are enough:
    #   1. mean distance from each real facility to its nearest proposed one
    #   2. overlap in WHICH demand cells each pattern covers (Jaccard)
    # Whichever objective scores best is your finding.
    raise NotImplementedError("B8 not written yet")


if __name__ == "__main__":
    main()
