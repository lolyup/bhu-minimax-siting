import runpy
from pathlib import Path
import pandas as pd
from src.expansion.routing import run as routing
from src.expansion.study import run as study
from src.expansion.verify import run as verify
from src.expansion.report import run as report

fixture=runpy.run_path(str(Path(__file__).parent/'person_a/test_pipeline.py'))['fixture']

def test_full_expansion_pipeline(tmp_path):
    from src.facilities.a5_candidates import run as candidates
    fixture(tmp_path); candidates(tmp_path); routing(tmp_path)
    plans=study(tmp_path,time_limit=10)
    assert len(plans)==75
    table=pd.read_csv(tmp_path/'expansion/scenario_solutions.csv')
    assert len(table)==27 and table.status.eq('OPTIMAL').all()
    report(tmp_path)
    assert 'worst-case shortfall' in (tmp_path/'expansion/REPORT.md').read_text(encoding='utf-8')
    assert '<svg' in (tmp_path/'expansion/index.html').read_text(encoding='utf-8')
    proof=verify(tmp_path,replay=True)
    assert proof['cross_evaluations_checked']==675
    assert proof['fresh_directory_replay']['status']=='passed'
