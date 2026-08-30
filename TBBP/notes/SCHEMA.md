# Schema — the contract between Person A and Person B

Agreed Day 0. **Do not change anything here without the other person present.**

This file is what lets two people work in parallel for a week without waiting
on each other. Person A builds files to this spec; Person B writes code that
reads this spec. Neither needs the other's code to exist yet.

Everything is stored in **EPSG:4326** (latitude / longitude). Convert to
EPSG:32643 in memory when you need metres, and convert back before saving.

---

## `processed/facilities.gpkg` — Person A produces, Person B consumes

Layer `facilities`. One row per real basic health unit.

| column | type | notes |
|---|---|---|
| `fac_id` | str | stable id, e.g. `BHU_0031`. Never reused, never renumbered. |
| `name` | str | as published |
| `district` | str | `Lahore` or `Kasur` |
| `tehsil` | str | must match a name in `config.TEHSILS` |
| `union_council` | str | may be blank |
| `address` | str | the original text that was geocoded |
| `lat`, `lon` | float | EPSG:4326 |
| `source` | str | `official` / `osm` / `places` / `official+osm` |
| `geocode_conf` | str | `high` / `medium` / `low` / `failed` |
| `verified` | bool | `True` only if a human looked at satellite imagery |
| `in_buffer` | bool | `True` if outside the study area but inside the 15 km buffer |
| `geometry` | Point | |

---

## `processed/demand.gpkg` — Person B produces, Person A consumes

Layer `demand`. One row per 500 m cell with people in it.

| column | type | notes |
|---|---|---|
| `cell_id` | int | 0..n-1, stable ordering — **the row order of the travel-time matrix** |
| `pop` | float | people in this cell (WorldPop) |
| `pop_prev` | float | earlier year, if collected; else null |
| `builtup_frac` | float | 0–1, share of the cell that is built up |
| `rwi` | float | relative wealth index; higher = wealthier |
| `rwi_tercile` | int | 1 = poorest third, 3 = wealthiest third |
| `tehsil` | str | which tehsil the cell centre falls in |
| `geometry` | Point | cell centroid, EPSG:4326 |

**`cell_id` ordering is load-bearing.** The travel-time matrix has one row per
cell in this exact order. If Person B ever re-generates this file, Person A's
matrices are invalid and must be rebuilt.

---

## `processed/candidates.gpkg` — Person A produces

Layer `candidates`.

| column | type | notes |
|---|---|---|
| `site_id` | int | 0..m-1 — **the column order of the travel-time matrix** |
| `is_existing` | bool | `True` if this candidate is a real facility |
| `fac_id` | str | filled only where `is_existing` is True |
| `geometry` | Point | EPSG:4326 |

---

## `processed/study_area.gpkg` — Person B produces

Two layers:

- `area` — the five tehsils dissolved into one polygon, with a `tehsil` layer alongside for reporting
- `area_buffered` — the same, buffered by `config.BUFFER_KM`

---

## Travel-time matrices — built together (task J1)

`processed/tt_candidates.npz`

| key | shape | notes |
|---|---|---|
| `matrix` | (n_demand, n_candidates) | minutes, float32. `inf` where unreachable. |
| `cell_ids` | (n_demand,) | must equal `demand.cell_id` order |
| `site_ids` | (n_candidates,) | must equal `candidates.site_id` order |

`processed/tt_actual.npz` — same, but columns are real facilities, with
`fac_ids` instead of `site_ids`.

---

## Results files

| file | owner | columns |
|---|---|---|
| `coverage_actual.csv` | A | `tehsil, pop, n_facilities, covered_pop, coverage` |
| `results_by_tehsil.csv` | B | `tehsil, pop, density, n_facilities, cov_actual, cov_optimal, gap_pts` |
| `objective_fit.csv` | B | `objective, mean_dist_m, jaccard, rank` |
| `sensitivity.csv` | B | `case, cov_actual, cov_optimal, gap_pts, delta_vs_base` |
| `osm_density.csv` | B | `tehsil, road_km, builtup_km2, km_per_km2, ratio_to_model_town` |
| `speed_validation.csv` | Both | `pair_id, modelled_min, google_min, diff_min` |
