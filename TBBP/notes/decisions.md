# Decisions log

One line per decision: what you chose, and why. Append, never rewrite.

On day 13 this file writes half your methods section. In an interview it is
the difference between remembering what you did and reconstructing it.

Format: `YYYY-MM-DD · initials · decision — reason`

---

- 2026-__-__ · __ · Study area = Model Town, Raiwind, Kot Radha Kishan, Pattoki, Kasur — contiguous transect from dense urban to rural, with an independent urban anchor at each end so "far from Lahore" can be told apart from "not a city".
- 2026-__-__ · __ · Analysis on a fixed 500 m grid, not tehsil units — Punjab redrew Lahore's tehsil boundaries in August 2024, so cross-year tehsil comparison is invalid.
- 2026-__-__ · __ · Ignoring the official urban/rural classification — Lahore district is recorded as 100% urban including Raiwind's farmland. Using density and built-up share instead.
- 2026-09-01 · B · Wealth source = Meta's Relative Wealth Index via HDX (raw/ind_pak_relative_wealth_index.csv, ~2.4km Bing-tile points). 1,545 points fall inside the buffered study area, rwi range -0.93 to 1.55 (higher = relatively wealthier, within-country rank only, not a currency value). Clipped precisely to the buffer polygon, not just its bounding box. See src/terrain/b4_wealth.py.
- 2026-09-01 · B · Built-up mask = ESA WorldCover 2021 v200, tile N30E072, keeping only class 50 ("built-up") as yes/no at native 10m resolution. 5.6% of the buffered study area is built-up (11.4M / 204.4M 10m cells) — consistent with a corridor that's mostly rural Kasur farmland with a dense Lahore core. See src/terrain/b3_builtup.py.
- 2026-09-01 · B · Population source = WorldPop 2020, "constrained, UN-adjusted" (raw/pak_ppp_2020_UNadj_constrained.tif) — constrained means cells over non-built land are already zeroed by WorldPop using satellite imagery, so the optimiser can't be tempted to cover farmland; UN-adjusted rescales the country total to UN estimates rather than raw census extrapolation. Buffered-area total ~15.7M people across 150,737 populated 100m cells. See src/terrain/b2_population.py.
- 2026-09-01 · B · Study area boundaries mix two sources — GADM's admin-3 layer for Pakistan only resolves to district level here (confirmed by inspection: NAME_3 = Kasur, Lahore, Nankana Sahib, Okara...), and UN OCHA's COD-AB admin3 (raw/pak_admin3.geojson) only has the pre-August-2024 Lahore tehsils ("Lahore City", "Lahore Cantt"), not Model Town or Raiwind, because it predates Punjab's 2024 Lahore tehsil split. OpenStreetMap's community-mapped boundary relations already have both new tehsils (verified by bounding box: Raiwind relation 16320538, Model Town relation 16320536). Used OCHA COD-AB for the three Kasur-district tehsils (unaffected by the reform) and OSM relations for Model Town/Raiwind. Dissolved area is a single contiguous Polygon (~3,526 km²), confirming the five tehsils are genuinely adjacent. See src/terrain/b1_study_area.py.
