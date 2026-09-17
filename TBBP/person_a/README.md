# Person A handoff

> Historical A-only handoff (7 September). Superseded by the full-study
> [implementation](../reports/IMPLEMENTATION.md), [results](../reports/RESULTS.md)
> and [review checklist](../reports/REVIEW_CHECKLIST.md). The user subsequently
> authorised both A and B work. `integrity.json` documents only the earlier
> A-only installation; `data/` contains the earlier 120-record snapshot.
> Current data lives in `interim/` and `processed/`, with expanded buffer coverage.

Work is limited to `src/facilities/a*.py`, `src/solve/a*.py`, `tests/person_a/`,
and this `person_a/` folder. Person B's terrain/evaluate files,
schema, helpers, requirements and joint J1/J2 modules are unchanged.
`integrity.json` records hashes before and after installation.

## Current state

A1: live official directory acquisition and normalisation implemented and run.
120 official directory entries were retrieved (39 Lahore, 81 Kasur).
This is the source inventory for both districts, not the final corridor count.
A2: 118 source coordinates pass a broad regional sanity check. Two need repair;
duplicate coordinates need review. These are not satellite-verified locations.
A3: an OSM healthcare extract was checked by name and distance. Your separate
places dataset has not been supplied, so that independent comparison is pending.
A4: reproducible 25-record human review queue and publication gate implemented.
A5-A11: implementations and synthetic integration tests complete. Real candidate
generation, optimisation and maps await facilities approval and Person B inputs.
The offline page accurately shows pending results until actual inputs are ready.

## Run from the TBBP directory

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-person-a.txt
.\.venv\Scripts\python.exe -m pytest tests/person_a -q
.\.venv\Scripts\python.exe -m src.solve.a_pipeline --check
```

The `--check` command returns exit code 2 when inputs are missing. That is an
explicit readiness failure, not a crash and not a completed study.

## Facilities workflow

```powershell
python -m src.facilities.a_official_download
python -m src.facilities.a_osm_download --bbox 30.65 73.5 31.8 74.85
python -m src.facilities.a2_geocode --lookup raw/person_a/osm_healthcare.json
python -m src.facilities.a3_crosscheck --reference raw/person_a/osm_healthcare.json
python -m src.facilities.a4_validate
```

The last command writes `interim/facility_review_queue.csv` and deliberately
refuses publication until its conditions are met. Fill decision (`accept` or
`reject`), reviewer, reviewed_at and evidence_url after inspecting satellite
imagery. Add rows for unresolved or duplicate locations, with optional
`corrected_lat,corrected_lon` columns. A machine never sets `verified=True`
without explicit review records. Preserve this file; do not replace it with a
fresh sample after inspecting it. The original seed is 42.

Run `a4_validate --reviews <review-file.csv>` when those records and Person B's
study-area GeoPackage exist. `--allow-unreviewed` is explicitly exploratory;
it is not how to obtain a defensible final study. The final inventory must also
include known BHUs in the 15 km buffer outside both districts where applicable;
the two-district directory import alone does not prove buffer completeness.

For the user's pre-existing places dataset, supply a separate CSV with
`name,lat,lon` and optional `external_id`. Pass it to A3 with `--reference`.
Do not use that validation dataset as A2's coordinate source if calling it
independent. Crosscheck output records match/ambiguous/no-match, never silently
adds a healthcare POI to the BHU inventory or treats no-match as nonexistence.

## Person B handoff

The following existing contract outputs are read only:

| Input | Needed by |
|---|---|
| `processed/study_area.gpkg`, layers `area`, `area_buffered`, `tehsils` | A4, A5, maps |
| `interim/builtup.tif`, binary 0/1 | A5 |
| `processed/demand.gpkg`, layer `demand` | all analysis |
| `processed/roads.graphml`, directed, edge `travel_time` in seconds | routing, road objective |

The existing B1 script writes `tehsils` (plural). Code follows that actual output;
the shared schema has a singular wording typo and has not been edited.

After review and inputs are available:

```powershell
python -m src.solve.a_pipeline --build-matrices --threshold-min 20
python -m src.solve.a_speed_validation
```

The pipeline builds only A's outputs. The original joint `j1_travel_matrix.py`
and `j2_speed_check.py` are preserved. `a_travel_matrix.py` and
`a_speed_validation.py` provide implementations for joint review. The speed
queue requires independent observations; no paid Google API is invoked.

The shared baseline is now 20 minutes in src/config.py, synchronized with user
approval. Person A CLI and function defaults read that shared setting. The
main README and decision log agree. The 15- and 45-minute sensitivity cases
remain deliberate alternatives; explicit --threshold-min overrides are recorded
in outputs. Person B should use config.THRESHOLD_MIN for the base comparison.
The original installation integrity report describes the earlier installation;
threshold_sync.json separately records this subsequently authorized sync.

## Mathematical contract

For coverage indicator a[i,j] = 1 if t[i,j] <= threshold, binary x[j] opens a
facility and binary y[i] covers demand. Maximise sum(w[i] y[i]), subject to
y[i] <= sum(a[i,j] x[j]). Fix external/buffer facilities open and constrain
sum(x) to the fixed external count plus the number of existing internal BHUs.
Existing internal locations remain candidates. Thus observed siting is feasible.

SCIP via OR-Tools handles fractional WorldPop weights directly (no rounding
population into integers). The 600-second default saves incumbent, bound,
status and elapsed time. The headline is 100 * actual / optimum only when
optimality is established. Otherwise report [100*actual/upper_bound,
100*actual/best_feasible] and label it as a bound interval.

Greedy maximises marginal additional coverage and breaks ties by input order.
The observed approximation gap is 100*(optimum-greedy)/optimum. If the optimum
is not proven, use the saved interval instead. The standard 1-1/e guarantee
applies to nonnegative weighted coverage with a cardinality budget; with fixed
facilities it applies to additional coverage over their baseline. This does not
extend automatically to capacities, costs or fairness constraints.

Routing is demand-to-facility on directed edges. Each endpoint's snap distance
adds a 5 km/h connector time. Snaps beyond 1 km become unreachable; these are
explicit modelling assumptions, not measured walking routes. Review their
sensitivity jointly. Demand/site IDs and geometry fingerprints detect stale
matrices. Population and matrix fingerprints detect stale exact results.

A9 weights: population; population in B's poorest tercile; population times
exp(-distance_to_major_road/1000m). The latter is a stated proximity proxy,
not a discovered policy and not proof of government intent. Missing wealth or
major-road data produces UNAVAILABLE, not a fabricated objective solution.

## Outputs and GitHub

`person_a/site/index.html` is a self-contained offline page. Double-click it.
After a real solve it embeds four maps generated under `figures/person_a/`.
Synthetic test results live only in temporary test directories and are never
published as Lahore findings.

The existing .gitignore excludes raw/interim/processed. For GitHub, code and
this folder will upload normally; rerun acquisition to recreate raw data.
`person_a/data/` includes small source/QA tables for review without changing
the shared ignore rules. These copies are labelled snapshots; the canonical
working files remain in interim/. The full OSM extraction is cached under raw/.

Source: https://pshealthpunjab.gov.pk/Home/BHU
Endpoint: https://pshealthpunjab.gov.pk/Home/BHUHospital/
OSM: https://www.openstreetmap.org/copyright (ODbL)
OR-Tools: https://developers.google.com/optimization/mip/mip_example
Church & ReVelle (1974), The maximal covering location problem,
https://doi.org/10.1111/j.1435-5597.1974.tb00902.x
Nemhauser, Wolsey & Fisher (1978), An analysis of approximations for maximizing
submodular set functions—I, https://doi.org/10.1007/BF01588971

No claims of facility completeness, current operation, human verification,
empirical speed validation or final coverage are supported yet.
