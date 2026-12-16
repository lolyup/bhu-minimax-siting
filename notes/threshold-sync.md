# Baseline threshold synchronization

2026-09-07: Person A explicitly authorized synchronizing the shared baseline
to 20 minutes before uploading to https://github.com/lolyup/TBBP.

src/config.py is now the single source for default travel-time coverage.
Person A CLI and analysis function defaults read config.THRESHOLD_MIN.
README coverage statements use 20 minutes. The existing 15- and 45-minute
sensitivity scenarios are intentionally unchanged.

Person B's terrain/evaluation implementations and joint J1/J2 modules were not
modified. Explicit run overrides must be propagated to comparison and sensitivity
outputs; files retain their actual threshold metadata.
