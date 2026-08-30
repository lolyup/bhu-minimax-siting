"""
Task B10 — Build the tehsil comparison table
Owner: Person B

Reads:  coverage_actual.csv, solution_exact.gpkg
Writes: processed/results_by_tehsil.csv

Run:    python -m src.evaluate/b10_results_table
"""

from src import config as C
from src.common import io


def main() -> None:
    # One row per tehsil: population, density, facilities, actual coverage,
    # optimal coverage, gap. The spine of the whole write-up — where Model
    # Town, Raiwind and rural Kasur are read against each other at a glance.
    raise NotImplementedError("B10 not written yet")


if __name__ == "__main__":
    main()
