# Your review and completion checklist

The automated A/B implementation is complete only when tests, the full run and replay pass.
The research is still provisional until the following human checks are complete.

1. Read RESULTS.md, the offline page person_a/site/index.html, tehsil results, sensitivity charts and source manifests.
2. Resolve every unresolved and collocated facility in interim/coordinate_duplicate_review.csv and bhu_geocoded.csv. Check active BHU status, precise entrance and duplicate source IDs. Never delete true separate clinics solely because coordinates coincide.
3. Fill interim/facility_review_queue.csv: accept/reject, your name, review date and evidence URL. Supply corrected_lat/corrected_lon where needed. Review buffer clinics as well; the original queue covers the regional inventory.
4. Inspect the three overlapping-tehsil clinic records and study-area boundaries. Agree a boundary assignment rule before treating tehsil comparisons as final.
5. Add your pre-existing places dataset as independent evidence, with source/date and stable IDs; rerun crosscheck. It must not determine the optimisation's candidate locations or be called independent if it derives from OSM.
6. Collect 20 genuinely independent same-mode travel-time observations using interim/speed_review_queue.csv. Record observed time in google_min (legacy column name; field timing is also allowed), observed_at and source. Do not copy model times into the observations. Run python -m src.solve.j2_speed_check --observations <file>.
7. Agree the scope: five-tehsil BHU corridor, driving, 20-minute baseline and 30-minute sensitivity. This does not study all Lahore, libraries or e-Khidmat centres.
8. Decide whether 2020 population is adequate. Before claims about current conditions, rerun with an appropriate newer population surface and document comparability; uniform population scaling is not a substitute.
9. Check land feasibility, capacity, staffing, opening hours and transport availability before interpreting suggested sites as practical recommendations.
10. After corrections, rerun strict validation and matrices: python -m src.run_study --reviews <completed-file> --matrices --replay. Do not use --exploratory for the reviewed release. Resolve every validation error; do not bypass it.
11. Have Person B inspect the terrain/border/RWI assumptions and Person A inspect the solver and candidate model. Each should independently explain actual/optimal coverage, greedy gap and solver bound gap.
12. Review publication rights/attributions and the GitHub diff. Keep raw API responses, large rasters and graph caches local. Credit Person B's existing commits and disclose automated assistance accurately.

No human review, field visit, independent-data validation, authorship claim or traffic calibration has been invented.
