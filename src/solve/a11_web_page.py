"""A11: self-contained, offline research page generated from real outputs only."""
import html
import json
from src import config as C
from src.solve.a_runtime import parser

STYLE='''body{margin:0;background:#f4f7fa;color:#182c40;font:17px/1.65 system-ui,sans-serif}main{max-width:1080px;margin:auto;padding:48px 24px}header{border-top:7px solid #287e8d;padding-top:28px}h1{font-size:clamp(32px,5vw,58px);line-height:1.1;max-width:900px;margin:14px 0 28px}h2{margin-top:42px;font-size:26px}.eyebrow{font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#287e8d}.status{background:#fff;padding:24px;border-left:5px solid #c25b2c}.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.metric{background:white;padding:24px}.metric strong{display:block;font-size:32px}figure{margin:24px 0;background:#fff;padding:14px}svg{width:100%;height:auto}a{color:#116477}code{overflow-wrap:anywhere}footer{border-top:1px solid #bdc9d4;margin-top:48px;padding-top:20px;font-size:14px}@media(max-width:650px){main{padding:24px 16px}.metrics{grid-template-columns:1fr}}'''

def run(root,threshold=C.THRESHOLD_MIN):
    source=root/'processed/comparison.json'; result=None
    if source.exists():
        result=json.loads(source.read_text())
        if result['threshold_min']!=threshold: raise ValueError('Report threshold disagrees with result')
    if result:
        exact=result['current_pct_of_achievable']; interval=result['current_pct_of_achievable_interval']
        ratio=f'{exact:.1f}%' if exact is not None else f'{interval[0]:.1f}–{interval[1]:.1f}%' if interval else 'Undefined'
        total=result['total_population']; actual=100*result['actual_covered_pop']/total
        best=100*result['best_feasible_covered_pop']/total
        body=f'<div class="metrics"><div class="metric"><strong>{ratio}</strong>of achievable coverage reached today</div><div class="metric"><strong>{actual:.1f}%</strong>of retained population covered today</div><div class="metric"><strong>{best:.1f}%</strong>covered by the best feasible placement</div></div>'
        gap=result['greedy_approximation_gap_pct']
        body+=f'<p>Solver status: {html.escape(result["solver_status"])}. Greedy approximation gap: '+(f'{gap:.2f}%.' if gap is not None else 'not yet certified as a single number; see the saved bound interval.')+'</p>'
        for name,title in [('actual','Existing facilities'),('optimal','Best modelled placement'),('uncovered','Currently uncovered population'),('objectives','Alternative objectives')]:
            path=root/f'figures/person_a/{name}.svg'
            if path.exists():
                svg=path.read_text(encoding='utf-8'); svg=svg[svg.index('<svg'):]
                body+=f'<figure>{svg}<figcaption>{title}</figcaption></figure>'
    else:
        body='<div class="status"><strong>Coverage results are pending.</strong><p>The facility inventory needs coordinate checks and human review. Population, built-up land, study boundaries and road inputs are required before the model can calculate coverage. No Lahore result has been estimated or invented.</p></div>'
        qa=root/'interim/geocoding_summary.json'
        if qa.exists():
            q=json.loads(qa.read_text())
            body+=f'<p>Source inventory: {q["total"]} official district records. {q["resolved"]} coordinates pass regional checks; {q["unresolved"]} remain unresolved. Human-verified records: {q["human_verified"]}. District totals are not the final corridor facility count.</p>'
        inventory=root/'person_a/site/inventory.svg'
        if inventory.exists():
            svg=inventory.read_text(encoding='utf-8'); svg=svg[svg.index('<svg'):]
            body+=f'<figure>{svg}<figcaption>Official coordinates pending location checks. No coverage is inferred from this map.</figcaption></figure>'
    text=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="A reproducible study of basic health unit coverage along the Lahore–Kasur corridor."><title>The Raiwind Transect | BHU access</title><style>{STYLE}</style></head><body><main><header><div class="eyebrow">The Raiwind Transect · Public facility access</div><h1>How much more could the same clinics reach?</h1><p>Model Town, Raiwind, Kot Radha Kishan, Pattoki and Kasur. A {threshold:g}-minute modelled trip to a basic health unit.</p></header>{body}<h2>The comparison</h2><p>We count each populated demand cell once if it can reach a clinic within the threshold. The integer program places the same number of internal clinics on candidate sites. Clinics outside the study boundary remain fixed in both scenarios. Candidate locations include existing clinics and a metric grid restricted to built-up pixels.</p><p>Current siting’s share of achievable coverage is actual covered population divided by optimal covered population. The greedy algorithm repeatedly chooses the site that reaches the most additional weighted population. Its observed gap is reported separately from the integer solver’s remaining bound gap.</p><h2>What the model can establish</h2><p>Results describe access under specified population, network, speed and candidate-site assumptions. If optimality is unproven, achievable coverage is an interval. Road proximity uses population multiplied by exp(−distance to a major road / 1,000 metres). Similarity to that objective does not establish government intent.</p><h2>What remains outside the model</h2><p>Capacity, staff, operating hours, cost, gendered mobility, land ownership and congestion are not represented. Built-up land is only a candidate-site proxy. OSM completeness and assumed speeds require independent checks. Coverage percentages use retained demand cells; any population excluded during grid preparation must also be reported.</p><h2>Sources and reproducibility</h2><p>The <a href="https://www.epi.gov.pk/wp-content/uploads/2021/09/list-of-epi-centres-punjab.pdf">official EPI centre list</a> is a historical seed source, not proof of a complete current BHU inventory. Road and geocoding evidence: <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors, ODbL</a>. Population input: WorldPop. Optimisation: <a href="https://developers.google.com/optimization/mip/mip_example">OR-Tools SCIP</a>.</p><p>The repository includes source manifests, input contracts, separate human-review files and exhaustive small-instance solver tests.</p><footer>No paid services, map tiles, trackers or external scripts are needed to view this page.</footer></main></body></html>'''
    text=text.replace('<h2>Sources and reproducibility</h2>', '<h2>Sources and reproducibility</h2><p>The primary inventory comes from the <a href="https://pshealthpunjab.gov.pk/Home/BHU">Punjab Health Department’s live BHU directory</a>. Source IDs and public coordinate fields are preserved, with the retrieval date and response hashes.</p>')
    charts=''
    for name,title in [('b11_coverage','Tehsil coverage comparison'),('b11_sensitivity','Sensitivity to model assumptions')]:
        path=root/f'figures/{name}.svg'
        if path.exists():
            svg=path.read_text(encoding='utf-8'); svg=svg[svg.index('<svg'):]
            charts+=f'<h2>{title}</h2><figure>{svg}</figure>'
    text=text.replace('<h2>The comparison</h2>',charts+'<h2>The comparison</h2>')
    meta=root/'processed/facilities.meta.json'
    exploratory=not meta.exists() or json.loads(meta.read_text()).get('mode')=='exploratory'
    if exploratory:
        banner='<div class="status"><strong>Exploratory model — not field-validated.</strong><p>Official facility coordinates still need human checks. Population is from 2020, built-up land from 2021, and roads/inventory from 2026. Driving speeds are assumed, not calibrated. These figures are a scenario, not measured current access.</p></div>'
        text=text.replace('</header>','</header>'+banner)
    text=text.replace('reached today','reached by the recorded inventory').replace('covered today','covered in the model')
    dest=root/'person_a/site/index.html'; dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text('\n'.join(line.rstrip() for line in text.splitlines())+'\n',encoding='utf-8'); return dest

def main():
    a=parser(__doc__).parse_args(); print(run(a.root,a.threshold_min))
if __name__=='__main__': main()
