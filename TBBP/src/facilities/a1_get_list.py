"""
Task A1 — Get the clinic list
Owner: Person A

Reads:  Punjab Portal BHU locator (manual/browser)
Writes: raw/bhu_list.csv

Run:    python -m src.facilities/a1_get_list
"""

from src import config as C
from src.common import io


def main() -> None:
    # 1. Open the Punjab Portal BHU locator in a browser and see how it lists
    #    facilities — by district, tehsil or union council; addresses or coords.
    # 2. Extract every entry for Lahore and Kasur districts.
    # 3. If the site blocks scripts, copy by hand — there will not be thousands.
    # 4. Columns: name, district, tehsil, union_council, address, source
    #
    # STOP AND TALK if fewer than ~40 facilities exist across both districts,
    # or if there are no addresses at all. That changes the whole project.
    raise NotImplementedError("A1 not written yet")


if __name__ == "__main__":
    main()
