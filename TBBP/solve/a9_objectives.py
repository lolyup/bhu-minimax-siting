"""
Task A9 — Solve for three different goals
Owner: Person A

Reads:  tt_candidates.npz, demand.gpkg
Writes: processed/solutions_by_objective.gpkg

Run:    python -m src.solve/a9_objectives
"""

from src import config as C
from src.common import io


def main() -> None:
    # Re-run a7 for each objective in C.OBJECTIVES, changing ONLY the weight
    # on each demand cell:
    #   population   -> pop
    #   poorest      -> pop where RWI in the bottom third, else 0
    #   road_access  -> pop weighted by major-road frontage
    # You now have three theories of what the government was doing.
    raise NotImplementedError("A9 not written yet")


if __name__ == "__main__":
    main()
