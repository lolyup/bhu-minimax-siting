"""
Task A8 — Solve it again, crudely
Owner: Person A

Reads:  tt_candidates.npz, demand.gpkg
Writes: processed/solution_greedy.gpkg

Run:    python -m src.solve/a8_solve_greedy
"""

from src import config as C
from src.common import io


def main() -> None:
    # Repeatedly add whichever site covers the most people not yet covered.
    # ~20 lines. Report greedy vs exact — the approximation gap.
    raise NotImplementedError("A8 not written yet")


if __name__ == "__main__":
    main()
