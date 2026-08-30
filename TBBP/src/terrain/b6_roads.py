"""
Task B6 — Download the roads
Owner: Person B

Reads:  OpenStreetMap via OSMnx
Writes: processed/roads.graphml

Run:    python -m src.terrain/b6_roads
"""

from src import config as C
from src.common import io


def main() -> None:
    # ox.graph_from_polygon(buffered_area, network_type="drive")
    # then add_edge_speeds() and add_edge_travel_times().
    # Save the graph so you never download it twice.
    raise NotImplementedError("B6 not written yet")


if __name__ == "__main__":
    main()
