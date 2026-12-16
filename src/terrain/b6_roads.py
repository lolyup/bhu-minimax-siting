"""
Task B6 — Download the roads
Owner: Person B

Reads:  OpenStreetMap, live, via OSMnx (buffered study area polygon)
Writes: processed/roads.graphml

Run:    python -m src.terrain.b6_roads

Downloads the drivable road network once, tags every road segment with an
assumed speed (from OSM's maxspeed tag where present, else osmnx's default
by road type) and a travel time, then saves the whole graph to disk so
nobody has to hit OpenStreetMap again for the rest of the project.
"""

import geopandas as gpd
import osmnx as ox

from src import config as C
import json

def clip_country():
    path=C.PROCESSED/'roads.graphml'
    graph=ox.load_graphml(path)
    country=gpd.read_file(C.RAW/'pak_admin0.geojson').to_crs(C.CRS_LATLON).union_all()
    before=len(graph); graph=ox.truncate.truncate_graph_polygon(graph,country)
    ox.save_graphml(graph,path)
    (C.PROCESSED/'roads.meta.json').write_text(json.dumps(dict(nodes=len(graph),edges=len(graph.edges),
        removed_outside_pakistan=before-len(graph),routing_region='Pakistan only',retain_all_components=True,
        note='Speeds are modelled from OSM tags and road-class imputation, not observed traffic.'),indent=2),encoding='utf-8')
    return graph


def main() -> None:
    area = gpd.read_file(C.PROCESSED / "study_area.gpkg", layer="area_buffered")
    polygon = area.geometry.iloc[0]

    ox.settings.log_console = True
    G = ox.graph_from_polygon(polygon, network_type="drive", retain_all=True)
    G = ox.add_edge_speeds(G)
    G = ox.add_edge_travel_times(G)

    out_path = C.PROCESSED / "roads.graphml"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ox.save_graphml(G, out_path)
    G=clip_country()

    n_nodes, n_edges = len(G.nodes), len(G.edges)
    print(f"wrote {out_path}  ({n_nodes:,} nodes, {n_edges:,} edges)")


if __name__ == "__main__":
    main()
