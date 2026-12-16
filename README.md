# The Raiwind Transect

> **Preprint (SSRN):** [Where should the Next Basic Health Units Go? Minimax-regret Site Selection under Travel-Time Uncertainty in the Lahore-Kasur Corridor, Pakistan](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7666241)

## Current release: BHU expansion under travel uncertainty (version 2)

The revised [research paper](publication/BHU_Expansion_Lahore_Kasur.pdf)
is the main narrative. See the [response to critiques](publication/REVIEW_RESPONSE.md)
and [reproduction guide](publication/REPRODUCE.md). It retains the original
question and scenario design; the publication revision clarifies the routing
accounting, equity interpretation and numerical tolerances.

**Where should the next BHUs go?** Keep all 145 recorded clinics fixed and
compare additions of 1, 3 or 5 across 15/20/30-minute targets and road-speed
multipliers of 0.75/1/1.25. This is a completed **exploratory computational
case study**, not a field-validated investment recommendation.

Read the [version-2 report](expansion/REPORT.md), open the self-contained
[research page](expansion/index.html), and follow the
[review checklist](expansion/REVIEW_CHECKLIST.md).
The [verification record](expansion/verification.json) documents 675 score
checks and a fresh-directory analytical replay. Source code is in
`src/expansion`; tests cover directional segment attachment and exact/robust
optimisation. The older relocation study below is preserved as history.

After installing the requirements and preparing the original inputs, run:

```bash
python -m src.expansion.run --replay
python -m pytest -q
```

Add `--route` to rebuild segment-split routing from `processed/roads.graphml`.
Without it, the saved routing matrix is reused and point identifiers and
coordinates are checked; this does not refresh the road snapshot.
The speed-robust comparison distinguishes genuine trade-offs from arbitrary
choices between equally optimal sites. It does not claim a new algorithm.

## Historical version 1: relocation study

The full automated A/B workflow is implemented. Results are **exploratory**, not
field-validated: read [results](reports/RESULTS.md), the
[human review checklist](reports/REVIEW_CHECKLIST.md), and the offline
[research page](person_a/site/index.html). Historical task notes below describe
the original division of work; they are not current completion evidence.

The scope is BHUs in five tehsils, not all public facilities across Lahore.
The baseline is **20 minutes**, with **30 minutes** among the sensitivity cases.
Similarity to an objective does not establish government intent.

### Reproduce (Python 3.11)

From the repository root, install `requirements.txt` and
`requirements-person-a.txt`. No API key or paid service is needed.

```bash
python -m src.facilities.a_official_download --include-neighbours
python -m src.facilities.a_osm_download --bbox 30.65 73.5 31.8 74.85
python -m src.facilities.a2_geocode
python -m src.facilities.a3_crosscheck --reference raw/person_a/osm_healthcare.json
python -m src.run_study --download --exploratory --matrices --replay
python -m pytest -q
```

The downloader caches public files; road downloads can take time under OSM rate
limits. Independent places evidence and real journey observations are separate
human inputs. If no OSM geocoding cache exists, use
`python -m src.facilities.a_osm_download --bbox 30.65 73.5 31.8 74.85` before A2/A3.
After completing reviews, replace `--exploratory` with `--reviews <file>`.
Large raw rasters and road graphs stay out of Git; source manifests and downloader
code identify them. See `reports/IMPLEMENTATION.md` for methodological corrections.

Measuring how well Punjab's basic health units cover the people who live along
a corridor running from Lahore's dense core, through Raiwind on the city's
edge, and out into rural Kasur — and working out what that placement was
actually optimised for.

Two people, fourteen days, no budget.

---

## The question

Punjab's government runs small clinics called basic health units. Someone
decided where to put them. We check that work in three steps:

1. **What exists.** Share of the corridor's population within 20 minutes'
   drive of a clinic today.
2. **What was possible.** Place the *same number* of clinics anywhere sensible
   to reach the most people. The difference is the headline.
3. **What was it optimising for?** Re-solve for three different goals —
   most people, poorest people, major-road access — and see which pattern the
   real clinics most resemble. That is the finding: not "they got it wrong",
   but *what the placement behaves as though it were trying to do*.

## Study area

Five contiguous tehsils, dense urban to rural, with an independent urban
anchor at each end:

| tehsil | district | role |
|---|---|---|
| Model Town | Lahore | dense urban comparison point |
| **Raiwind** | Lahore | low-density city edge — the main subject |
| Kot Radha Kishan | Kasur | outer fringe, rural |
| Pattoki | Kasur | rural with an industrial town |
| Kasur | Kasur | second, independent urban centre |

---

## Setup

```bash
git clone <this repo>
cd <this repo>
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# No Google Maps key is needed for the implemented workflow.
```

Run everything as a module from the repo root, so imports resolve:

```bash
python -m src.terrain.b1_study_area
```

---

## How the work splits

Two halves that run in parallel for a full week and meet exactly once.

| | Person A — facilities & solver | Person B — terrain & evidence |
|---|---|---|
| **Owns** | `src/facilities/`, `src/solve/` | `src/terrain/`, `src/evaluate/` |
| **Stage 1** | find the clinics, geocode, verify | boundaries, population, built-up, wealth, demand grid |
| **Stage 2** | candidate sites | roads, road-density test |
| **Stage 3** | coverage, exact solve, greedy, three objectives | objective fit, sensitivity, results table |
| **Stage 4** | maps, web page | charts, README, clean rebuild |

**Shared files** — `src/config.py`, `src/common/io.py`, `notes/SCHEMA.md`,
`notes/report.md` — are changed only when you are both looking.

**They meet at `src/solve/j1_travel_matrix.py`.** Do that one side by side.
It is where mistakes from both halves collide.

---

## Run order

```
Day 0    src/config.py, notes/SCHEMA.md          (together)

Stage 1  A: facilities/a1 → a2 → a3 → a4         B: terrain/b1 → b2 → b3 → b4 → b5
Stage 2  A: facilities/a5                        B: terrain/b6 → b7
         solve/j1_travel_matrix  ← together
         solve/j2_speed_check    ← together
Stage 3  A: solve/a6 → a7 → a8 → a9              B: evaluate/b8 → b9 → b10
Stage 4  A: maps, web page                       B: charts, README, rebuild
```

---

## Folders

```
raw/         downloaded files — READ ONLY, never edit, never commit
interim/     half-processed working files
processed/   finished inputs and results — what the report is built from
figures/     maps and charts
notes/       schema, decisions log, validation log, report draft
src/         code, split by owner
```

Data folders are gitignored. Everything in them must be rebuildable from
`raw/` sources listed below — that is what task B12 verifies.

---

## Data sources

| what | where | notes |
|---|---|---|
| Basic health units | Punjab Portal BHU locator | official list; may need manual extraction |
| Facilities cross-check | OpenStreetMap via Overpass | `amenity=clinic\|doctors\|hospital` |
| Population | WorldPop 100 m constrained, UN-adjusted, PAK | modelled, not counted |
| Population (alt) | Meta/CIESIN High Resolution Settlement Layer, on HDX | 30 m; compare before choosing |
| Boundaries | GADM level 3, or OCHA Pakistan boundaries on HDX | check tehsil spellings |
| Built-up land | ESA WorldCover 10 m | |
| Wealth | Meta Relative Wealth Index, on HDX | ~2.4 km; use for ranking only |
| Roads | OpenStreetMap via OSMnx | coverage varies — see task B7 |
| Travel-time validation | Google Directions API | 20 sample pairs |

---

## Ground rules

1. **One coordinate system.** Store in EPSG:4326, convert to EPSG:32643 for
   metres. Mixing them throws no error — points just land in the wrong place.
2. **Never edit `raw/`.** Every change writes a new file downstream.
3. **Every script saves a file.** Nothing important lives only in a notebook.
4. **All settings in `src/config.py`.** Never type the same number twice.
5. **Buffer the study area by 15 km**, or everyone near the edge falsely
   appears to have no clinic.
6. **Solve the whole corridor at once; report by tehsil.** Splitting the
   optimisation invents access gaps that do not exist.
7. **Never compare across years using tehsil boundaries** — Punjab created
   five new Lahore tehsils in August 2024. Use the fixed 500 m grid.
8. **Ignore the official urban/rural field.** Lahore district is recorded as
   100% urban, including Raiwind's farmland.

---

## Definition of done

Six sentences you can say out loud on day 14 without checking anything:

- Current clinics reach **__%** of the corridor's population within 20 minutes.
- The best arrangement of the same number reaches **__%**.
- That gap is **__×** wider in Raiwind and rural Kasur than in Model Town.
- Of three goals tested, real placement most resembles **__**.
- The headline moves by at most **__ points** under any of five stress tests.
- Here are four things the method cannot see, and why the finding still holds.
