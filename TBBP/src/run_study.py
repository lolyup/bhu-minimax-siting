"""One entry point for the full study; exploratory mode never implies human validation."""
import argparse
from src import config as C

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--download',action='store_true',help='Retrieve public raw sources and roads')
    p.add_argument('--terrain',action='store_true',help='Rebuild terrain from cached raw data')
    p.add_argument('--exploratory',action='store_true',help='Permit unreviewed official coordinates; label all findings provisional')
    p.add_argument('--reviews',type=str)
    p.add_argument('--matrices',action='store_true')
    p.add_argument('--replay',action='store_true')
    args=p.parse_args()
    if args.download:
        from src.terrain.b0_download import main as download
        download()
    if args.terrain or args.download:
        import importlib
        for module in ['b1_study_area','b2_population','b3_builtup','b4_wealth','b5_demand_grid']:
            importlib.import_module('src.terrain.'+module).main()
    if args.download:
        from src.terrain.b6_roads import main as roads
        roads()
    from src.facilities.a4_validate import run as validate
    validate(C.ROOT,args.reviews,args.exploratory)
    from src.solve.a_pipeline import run as analysis
    analysis(C.ROOT,C.THRESHOLD_MIN,build_matrices=args.matrices)
    from src.terrain.b7_osm_density import main as density
    from src.evaluate.b8_objective_fit import run as fit
    from src.evaluate.b9_sensitivity import run as sensitivity
    from src.evaluate.b10_results_table import run as table
    from src.evaluate.b11_charts import run as charts
    from src.evaluate.b12_verify import run as verify
    from src.solve.a_speed_validation import run as speed
    from src.evaluate.report import run as report
    density(); fit(C.ROOT); table(C.ROOT); sensitivity(C.ROOT); charts(C.ROOT); speed(C.ROOT)
    report(C.ROOT)
    from src.solve.a11_web_page import run as page
    page(C.ROOT)
    verify(C.ROOT,args.replay)

if __name__=='__main__': main()
