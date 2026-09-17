"""Run version 2 without overwriting the version-1 relocation analysis."""
import argparse
from pathlib import Path
from src import config as C

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=C.ROOT)
    p.add_argument('--route',action='store_true',help='Rebuild partial-edge road-time matrix')
    p.add_argument('--replay',action='store_true',help='Repeat exact/minimax subset in a fresh temporary directory')
    p.add_argument('--time-limit',type=float,default=180)
    a=p.parse_args()
    if a.route:
        from src.expansion.routing import run
        run(a.root)
    from src.expansion.study import run as study
    from src.expansion.report import run as report
    from src.expansion.verify import run as verify
    study(a.root,a.time_limit); report(a.root); verify(a.root,a.replay)
    print('Expansion study completed. See expansion/REPORT.md and REVIEW_CHECKLIST.md.')

if __name__=='__main__': main()
