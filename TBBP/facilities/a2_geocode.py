"""
Task A2 — Turn addresses into map points
Owner: Person A

Reads:  raw/bhu_list.csv
Writes: interim/bhu_geocoded.csv

Run:    python -m src.facilities/a2_geocode
"""

from src import config as C
from src.common import io


def main() -> None:
    # Google Geocoding (accurate, free credit covers this) or Nominatim
    # (free, ~1 request/sec). Keep the original address next to the result so
    # failures stay traceable. Record the geocoder confidence if given.
    # Cache responses to disk — never re-pay for the same lookup.
    raise NotImplementedError("A2 not written yet")


if __name__ == "__main__":
    main()
