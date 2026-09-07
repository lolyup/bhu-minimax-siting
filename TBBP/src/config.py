"""
Every setting for the project lives here. Nothing else hard-codes a number.

Rule: if you want to change the threshold, the grid size, or the study area,
you change it HERE and nowhere else. If a number appears in two files, one of
them will eventually be wrong and nobody will notice.
"""

from pathlib import Path

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

RAW = ROOT / "raw"            # downloaded files — READ ONLY, never edit
INTERIM = ROOT / "interim"    # half-processed working files
PROCESSED = ROOT / "processed"  # finished inputs and results
FIGURES = ROOT / "figures"
NOTES = ROOT / "notes"

for _d in (RAW, INTERIM, PROCESSED, FIGURES, NOTES):
    _d.mkdir(exist_ok=True)

# --------------------------------------------------------------------------
# Study area
# --------------------------------------------------------------------------

# The transect: Lahore's dense core -> city edge -> rural Kasur.
# Names must match the boundary file's spelling exactly. Check before use.
TEHSILS = [
    "Model Town",        # dense urban comparison point
    "Raiwind",           # low-density city edge — the main subject
    "Kot Radha Kishan",  # outer fringe, rural
    "Pattoki",           # rural with an industrial town
    "Kasur",             # second, independent urban centre
]

DISTRICTS = ["Lahore", "Kasur"]

# Swap-ins if a tehsil turns out to be badly mapped (see task B7).
TEHSIL_FALLBACKS = ["Chunian", "Wagah", "Nishtar"]

# --------------------------------------------------------------------------
# Coordinate reference systems
# --------------------------------------------------------------------------
# Rule 1 of the project. Mixing these is the most common bug in map work and
# it throws no error — your points just quietly land in the wrong place.

CRS_LATLON = "EPSG:4326"   # storing latitude / longitude
CRS_METRIC = "EPSG:32643"  # UTM zone 43N — use whenever you need metres

# --------------------------------------------------------------------------
# Model parameters
# --------------------------------------------------------------------------

GRID_M = 500              # demand cell size in metres. Coarsen to 1000 if the
                          # travel-time matrix will not finish (task J1).
THRESHOLD_MIN = 20        # shared baseline: covered within this many minutes
THRESHOLD_ALTS = [15, 45]  # extra thresholds for sensitivity (task B9)
BUFFER_KM = 15            # facilities this far outside the area still count
MIN_POP_PER_CELL = 5      # drop near-empty cells to keep the matrix small

SOLVER_TIME_LIMIT_S = 600  # 10 minutes; report the gap if it hits this

SEED = 42                 # fix everything random, so runs are repeatable

# --------------------------------------------------------------------------
# Sensitivity cases (task B9)
# --------------------------------------------------------------------------

SENSITIVITY = {
    "pop_high":     {"pop_scale": 1.20},
    "pop_low":      {"pop_scale": 0.80},
    "slow_roads":   {"speed_scale": 0.75},
    "threshold_15": {"threshold_min": 15},
    "threshold_45": {"threshold_min": 45},
}

# --------------------------------------------------------------------------
# The three objectives we test (task A9)
# --------------------------------------------------------------------------

OBJECTIVES = [
    "population",   # cover the most people
    "poorest",      # cover the most people in the poorest third (uses RWI)
    "road_access",  # weight demand toward major-road frontage
]
