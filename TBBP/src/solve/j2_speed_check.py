"""
Task J2 — Check travel times against reality
Owner: TOGETHER

Reads:  frozen demand-to-facility matrix; optional independent observations
Writes: interim/speed_review_queue.csv or processed/speed_validation.csv

Run:    python -m src.solve/j2_speed_check
"""

from src import config as C
from src.common import io


def main() -> None:
    # Prepare 20 pairs without any paid API. Only supplied, independently
    # collected observations can produce empirical validation statistics.
    from src.solve.a_speed_validation import main as implementation
    implementation()


if __name__ == "__main__":
    main()
