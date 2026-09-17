"""
Task J1 — Build the travel-time table
Owner: TOGETHER — side by side

Reads:  demand.gpkg, candidates.gpkg, facilities.gpkg, roads.graphml
Writes: processed/tt_candidates.npz, processed/tt_actual.npz

Run:    python -m src.solve/j1_travel_matrix
"""

from src import config as C
from src.common import io


def main() -> None:
    # 1. Snap every demand cell and every site to its nearest road node.
    # 2. Shortest path by travel time, demand x candidates, and separately
    #    demand x real facilities.
    # 3. WATCH THE SIZE. A few thousand x a few hundred is fine. If it will
    #    not finish, set C.GRID_M = 1000 — a normal, defensible choice.
    #
    # This is where both halves meet and where a CRS mistake from either side
    # shows up as nonsense. Do it together.
    from src.solve.a_travel_matrix import main as implementation
    implementation()


if __name__ == "__main__":
    main()
