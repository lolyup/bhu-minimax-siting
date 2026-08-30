"""
Task A7 — Solve for the best possible
Owner: Person A

Reads:  tt_candidates.npz, demand.gpkg
Writes: processed/solution_exact.gpkg

Run:    python -m src.solve/a7_solve_exact
"""

from src import config as C
from src.common import io


def main() -> None:
    # Maximal covering location problem in OR-Tools CP-SAT:
    #   x[j] = 1 if a facility opens at candidate j
    #   y[i] = 1 if demand cell i is covered
    #   maximise  sum(pop[i] * y[i])
    #   s.t.      y[i] <= sum(x[j] for j within C.THRESHOLD_MIN of i)
    #             sum(x) == number of real facilities
    # Time limit C.SOLVER_TIME_LIMIT_S; record the gap if it hits the limit.
    # This is B — the second half of your headline.
    raise NotImplementedError("A7 not written yet")


if __name__ == "__main__":
    main()
