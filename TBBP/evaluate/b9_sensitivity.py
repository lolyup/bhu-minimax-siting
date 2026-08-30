"""
Task B9 — Try to break the result
Owner: Person B

Reads:  everything
Writes: processed/sensitivity.csv

Run:    python -m src.evaluate/b9_sensitivity
"""

from src import config as C
from src.common import io


def main() -> None:
    # Re-run the headline under every case in C.SENSITIVITY and record how
    # far it moves. If the conclusion survives all of them, say so. If it
    # does not, say that — an honest negative result is still a result.
    #
    # Do not cut this task. It is worth more than the greedy solve and the
    # third objective combined.
    raise NotImplementedError("B9 not written yet")


if __name__ == "__main__":
    main()
