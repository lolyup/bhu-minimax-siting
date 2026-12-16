"""B12: provenance manifest and analytical replay in a fresh temporary directory."""
from pathlib import Path
import hashlib
import json
import shutil
import tempfile
import sys
import platform
from importlib.metadata import version
from datetime import datetime,timezone
import numpy as np
from src.solve.a_runtime import parser,write_json

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def run(root,replay=False):
    required=['study_area.gpkg','demand.gpkg','facilities.gpkg','candidates.gpkg','roads.graphml',
        'tt_actual.npz','tt_candidates.npz','solution_exact.json','comparison.json',
        'solutions_by_objective.json','results_by_tehsil.csv','sensitivity.csv','objective_fit.csv']
    missing=[str(p) for name in required if not (p:=root/'processed'/name).exists()]
    if missing: raise FileNotFoundError('Missing outputs: '+', '.join(missing))
    manifest={}
    for folder in ['src','raw','interim','processed']:
        for path in (root/folder).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix!='.pyc' and path.name!='reproducibility.json':
                manifest[str(path.relative_to(root))]=dict(bytes=path.stat().st_size,sha256=sha(path))
    proof=dict(generated_at=datetime.now(timezone.utc).isoformat(),files=manifest,analytical_replay='not_run',
        note='Raw-to-terrain run is recorded in outputs; fresh-directory replay below covers analysis from frozen inputs, not an independent machine.')
    proof['environment']=dict(python=sys.version,platform=platform.platform(),packages={
        name:version(name) for name in ['numpy','pandas','geopandas','rasterio','shapely','pyproj','scipy','networkx','ortools','matplotlib']})
    if replay:
        from src.solve.a6_actual_coverage import run as actual
        from src.solve.a7_solve_exact import run as exact
        from src.solve.a8_solve_greedy import run as greedy
        with tempfile.TemporaryDirectory(prefix='tbbp-replay-') as td:
            clean=Path(td); (clean/'processed').mkdir()
            for name in ['study_area.gpkg','demand.gpkg','facilities.gpkg','candidates.gpkg','tt_actual.npz','tt_candidates.npz']:
                shutil.copy2(root/'processed'/name,clean/'processed'/name)
            baseline=json.loads((root/'processed/solution_exact.json').read_text()); threshold=baseline['threshold_min']
            actual(clean,threshold); result=exact(clean,threshold,120); comparison=greedy(clean,threshold)
            if baseline['status']=='OPTIMAL' and result['status']=='OPTIMAL':
                if not np.isclose(result['objective'],baseline['objective']): raise AssertionError('Replay objective differs')
            else:
                if result['objective']>baseline['upper_bound']+1e-4: raise AssertionError('Replay contradicts bound')
            proof['analytical_replay']=dict(status='passed',objective=result['objective'],solver_status=result['status'],
                comparison=comparison,note='Distinct equal-optimal site sets are allowed')
    write_json(root/'processed/reproducibility.json',proof); return proof

def main():
    p=parser(__doc__); p.add_argument('--replay',action='store_true')
    a=p.parse_args(); run(a.root,a.replay)
if __name__=='__main__': main()
