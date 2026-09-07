"""Run Person A's analysis against available inputs; no Person B code is executed."""
from src.solve.a_runtime import parser,write_json
from src import config as C

REQUIRED=['processed/facilities.gpkg','processed/study_area.gpkg','processed/demand.gpkg',
          'processed/roads.graphml','interim/builtup.tif']

def run(root,threshold=C.THRESHOLD_MIN,check_only=False,build_matrices=False):
    missing=[path for path in REQUIRED if not (root/path).exists()]
    status=dict(threshold_min=threshold,ready=not missing,missing=missing)
    write_json(root/'person_a/status.json',status)
    if check_only or missing:
        from src.solve.a11_web_page import run as page
        page(root,threshold)
        print('READY' if not missing else 'WAITING FOR INPUTS: '+', '.join(missing)); return status
    from src.facilities.a5_candidates import run as candidates
    from src.solve.a_travel_matrix import run as travel
    from src.solve.a6_actual_coverage import run as actual
    from src.solve.a7_solve_exact import run as exact
    from src.solve.a8_solve_greedy import run as greedy
    from src.solve.a9_objectives import run as objectives
    from src.solve.a10_maps import run as maps
    from src.solve.a11_web_page import run as page
    if build_matrices:
        candidates(root); travel(root)
    actual(root,threshold); exact(root,threshold); greedy(root,threshold)
    objectives(root,threshold); maps(root,threshold); page(root,threshold)
    return status

def main():
    p=parser(__doc__); p.add_argument('--check',action='store_true'); p.add_argument('--build-matrices',action='store_true')
    a=p.parse_args(); status=run(a.root,a.threshold_min,a.check,a.build_matrices)
    if not status['ready']: raise SystemExit(2)
if __name__=='__main__': main()
