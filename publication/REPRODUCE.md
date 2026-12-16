# Reproduce the frozen expansion study

The reproduction archive is different from the earlier small results ZIP.
It contains the project's Git-tracked files and this publication revision,
including code, tests, prepared spatial inputs and expansion/routing_v2.npz.
Large raw rasters, the road graph, environments and caches are excluded.
The paper builder is in publication/build_paper.py; it uses ReportLab and
Windows Georgia/Arial fonts. The analytical workflow does not need that builder.

## 1 Frozen-input analysis

Use Python 3.11. The recorded numerical environment is in
expansion/verification.json. From the nested TBBP directory:

```text
python -m pip install -r requirements.txt -r requirements-person-a.txt
python -m src.expansion.run --replay
python -m pytest -q
python -m src.expansion.publication_figures
```

The original requirements pin Shapely 2.0.6; the executed study used 2.1.2.
For closer environment matching, install shapely==2.1.2 after the requirements.
Dependencies may need a platform-specific GDAL setup. No paid API key is required.
The new figures and publication audit do not change the optimisation objectives.

Code fingerprints can differ after line-ending conversion; that invalidates
checkpoints and causes fresh solves. Changed tied site IDs do not necessarily
mean changed objective values. The replay compares objectives, not arbitrary ties.

## 2 Rebuild routes

`python -m src.expansion.run --route --replay` also requires the excluded
processed/roads.graphml. The expected frozen graph hash is in
expansion/routing_meta.json. The repository provides the downloader and road
construction code, but a newly downloaded OSM snapshot is not guaranteed to
reconstruct the same historical graph. Frozen-matrix replay remains available.

## 3 Refresh source data

Follow the root README and reports/SOURCES.md for acquisition and provenance.
A refresh changes the input snapshot and is a new analysis, not evidence of
reproducing the old one. Review source-specific licences before redistributing
raw inputs. File absence from the small results ZIP did not mean absence from
the original repository.

## Verification boundary

The 38 tests and frozen-input replay establish internal computational checks.
They do not establish field validity or an independently replicated environment.
The PDF is the main research narrative; tables and maps are supplements.
Both authors should approve their names, contributions and claims before submission.
