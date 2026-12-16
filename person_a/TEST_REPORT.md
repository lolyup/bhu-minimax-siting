# Verification

25 tests passed under Python 3.11 using requirements-person-a.txt's main library
versions. Third-party deprecation warnings remain; no test failures.

- Twelve seeded weighted instances: exact OR-Tools solutions checked against
  exhaustive enumeration, with and without fixed buffer facilities.
- Greedy approximation lower guarantee checked against known optima.
- Zero budget, zero weights, empty candidate set, overlap, unreachable demand,
  invalid inputs, stable tie handling and unproven-optimum intervals.
- Directed travel-time orientation and rejection of excessively distant snaps.
- Matrix row ordering and geometry changes rejected.
- Population changes invalidate saved exact solutions.
- Ambiguous and invalid geocoding remains unresolved; match checks require
  both spatial proximity and name similarity.
- Human review gate creates a review queue and refuses to invent validation.
- Missing inputs produce a waiting page without fake coverage.
- Complete synthetic input -> candidates -> matrices -> actual/exact/greedy ->
  three objectives -> four maps -> embedded offline report.
- Person B's input files remain byte-identical after the integration test.

The official coordinate inventory map and a generated synthetic objective-map
comparison were visually inspected. Synthetic results are only test fixtures;
they are not included as research results in the delivered repository.

The actual Lahore/Kasur analysis cannot yet be verified end to end: study area,
population, built-up mask, roads, independent places and human review are still
missing. Public directory acquisition and OSM extraction ran successfully.
