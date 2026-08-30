"""
Task A4 — Eyeball 25 points, publish the facility file
Owner: Person A

Reads:  interim/bhu_matched.csv
Writes: processed/facilities.gpkg

Run:    python -m src.facilities/a4_validate
"""

from src import config as C
from src.common import io


def main() -> None:
    # 1. Sample 25 with the fixed seed (C.SEED) so the sample is repeatable.
    # 2. Check each against satellite imagery by eye. Is there a building?
    # 3. Record the hit rate in notes/validation.md — that number goes in the
    #    report and is worth more than any amount of code.
    # 4. Write processed/facilities.gpkg to the schema in notes/SCHEMA.md.
    raise NotImplementedError("A4 not written yet")


if __name__ == "__main__":
    main()
