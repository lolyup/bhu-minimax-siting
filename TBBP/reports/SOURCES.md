# Sources and attribution

Exact downloaded URLs and SHA-256 hashes are in `raw/terrain_sources.json` and
`processed/reproducibility.json`. Cached files retain retrieval dates; a rerun
does not make old source contents current.

| Input | Source / vintage | Use and limitation |
| --- | --- | --- |
| Population | [WorldPop](https://www.worldpop.org/), Pakistan 2020 constrained UN-adjusted counts | Approx. 100 m count raster; not 2026 population; WorldPop CC BY 4.0 attribution |
| Built-up land | [ESA WorldCover](https://esa-worldcover.org/en/data-access), 2021 v200, N30E072 | 10 m class 50 only; CC BY 4.0; built-up is not land availability |
| Administrative geometry | [OCHA/HDX Pakistan COD boundaries](https://data.humdata.org/dataset/cod-ab-pak), downloaded 2026 | Mixed with newer OSM Lahore tehsils; boundary overlaps require review; retain provider metadata |
| Model Town / Raiwind geometry | [OpenStreetMap](https://www.openstreetmap.org/copyright), relations 16320536 / 16320538 | OSM contributors, ODbL; date is snapshot date, not legal boundary certification |
| Roads and healthcare crosscheck | [OpenStreetMap](https://www.openstreetmap.org/copyright), 2026 snapshots | ODbL attribution; road speeds imputed; facilities extract is incomplete |
| Relative wealth | [Meta/HDX Relative Wealth Index](https://data.humdata.org/dataset/relative-wealth-index) | Country-filtered India/Pakistan file, nearest point; relative proxy, not income or a contemporaneous census |
| BHU inventory | [Punjab Health Department directory](https://pshealthpunjab.gov.pk/Home/BHU), September 2026 snapshots | Public facility fields, no staff contact details; check active status and coordinate accuracy |
| Historical inventory seed | [EPI Punjab list](https://www.epi.gov.pk/wp-content/uploads/2021/09/list-of-epi-centres-punjab.pdf) | Historical reference only; not the primary current inventory |

Review source-specific reuse terms before redistributing raw data. Public access
alone is not a licence. Large raw files are excluded from Git; the project links
to original publishers and supplies downloader/provenance code.

WorldCover acknowledgement: © ESA WorldCover project 2021 / Contains modified
Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
Zanaga et al. (2022), ESA WorldCover 10 m 2021 v200,
[doi:10.5281/zenodo.7254221](https://doi.org/10.5281/zenodo.7254221).
