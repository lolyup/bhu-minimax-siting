"""Build the bounded research paper from reviewed frozen outputs (no new solves)."""
from pathlib import Path
import csv,json,re,sys
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT,TA_CENTER
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'publication'
OUT.mkdir(parents=True,exist_ok=True)
DATA=ROOT/'expansion'
def rows(name):
    with (DATA/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
audit=json.loads((DATA/'publication_audit.json').read_text())
ev=rows('cross_evaluation.csv'); cases=rows('scenario_solutions.csv'); robust=rows('robust_speed_summary.csv')
def record(plan,scenario):return next(r for r in ev if r['plan']==plan and r['scenario']==scenario)
def num(v):return f'{float(v):,.0f}'
fonts=Path('C:/Windows/Fonts')
for name,file in [('Body','georgia.ttf'),('BodyBold','georgiab.ttf'),('Sans','arial.ttf'),('SansBold','arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(fonts/file)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='Body',boldItalic='BodyBold')
pdfmetrics.registerFontFamily('Sans',normal='Sans',bold='SansBold',italic='Sans',boldItalic='SansBold')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='Text',fontName='Body',fontSize=10.4,leading=15,spaceAfter=9))
styles.add(ParagraphStyle(name='PaperTitle',fontName='SansBold',fontSize=24,leading=29,spaceAfter=13,textColor=colors.black))
styles.add(ParagraphStyle(name='Head',fontName='SansBold',fontSize=16,leading=20,spaceAfter=13))
styles.add(ParagraphStyle(name='Sub',fontName='SansBold',fontSize=11,leading=15,spaceBefore=8,spaceAfter=7))
styles.add(ParagraphStyle(name='SmallPaper',fontName='Sans',fontSize=8.4,leading=11.5,spaceAfter=8))
styles.add(ParagraphStyle(name='CellPaper',fontName='Sans',fontSize=9,leading=12))
styles.add(ParagraphStyle(name='EquationPaper',fontName='Body',fontSize=10.4,leading=17,leftIndent=18,spaceAfter=9))
story=[]; markdown=[]
def p(text,style='Text'):
    story.append(Paragraph(text,styles[style])); markdown.append(re.sub('<[^>]+>','',text)+'\n')
def h(text):p(text,'Head')
def sub(text):p(text,'Sub')
def page():story.append(PageBreak());markdown.append('\n---\n')
def table(headers,data,widths):
    text=[[Paragraph(escape(str(v)),styles['CellPaper']) for v in row] for row in [headers,*data]]
    t=Table(text,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5edf1')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#d9d9d9')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    story.extend([t,Spacer(1,10)])
    markdown.extend(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |',*['| '+' | '.join(map(str,r))+' |' for r in data],''])
def fig(file,width,caption):
    path=DATA/'figures'/file; iw,ih=ImageReader(str(path)).getSize()
    story.append(KeepTogether([Image(str(path),width=width,height=width*ih/iw),Spacer(1,4),Paragraph(caption,styles['SmallPaper'])]))
    markdown.append(f'![{caption}](../expansion/figures/{file})\n')

p('Where Should the Next BHUs Go?','PaperTitle')
p('Expansion planning in the Lahore-Kasur corridor','Sub')
p('Ibrahim Haroon and Kashir Zaman<br/>18 September 2026 | An exploratory study','SmallPaper')
sub('Abstract')
p('Where would new basic health units (BHUs) do the most to improve access, and would those locations still be useful if journeys took longer than expected? We examine five tehsils in the Lahore-Kasur corridor, keeping 145 recorded clinics in place and choosing from 1,486 possible new locations. We test additions of one, three and five BHUs under three travel-time targets and three road-speed assumptions. Integer programming gives the best coverage for each case; a greedy method provides a simpler comparison. We then choose sites that minimise the largest loss against those case-specific optima. We also check whether a different, equally good baseline plan could achieve the same protection.')
p('For three new BHUs and a 20-minute target, the robust plan reduces worst-case regret from 42,042 to 10,891 modelled people, even when compared with the best baseline-optimal alternative. That 74.1% reduction comes at a cost: additional baseline coverage falls from 19,267 to 11,075 people, a loss of 42.5%. Greedy matches the recorded optimum in 17 of 18 multi-site cases. Although 96.5% of the robust plan\'s baseline gain goes to the lower-wealth group, it reaches fewer people in that group overall. The results concern geographic access. They do not show how many patients a clinic could treat or whether a proposed site is suitable for construction.')
p('<b>Keywords:</b> Basic health units; facility location; geographic access; minimax regret; Lahore-Kasur; travel-time uncertainty','SmallPaper')
sub('1. Introduction')
p('A clinic location can look attractive under one set of travel assumptions and less useful under another. This matters when a limited number of new facilities must serve areas beyond the reach of an existing network. The location decision depends not only on where people live, but also on which journeys the road model considers possible and how quickly those journeys can be made.')
p('This paper asks where the next BHUs should go in five tehsils of the Lahore-Kasur corridor, and how those choices perform when assumed road speeds change. It examines separate budgets of one, three and five new clinics while leaving the existing inventory in place. These budgets illustrate small expansions; they are not estimates of clinical need or stages in a construction programme.')
p('We compare the largest additional population coverage attainable in each scenario with a plan chosen to minimise worst-case regret. A second comparison searches among equally good baseline plans. This matters because an apparent benefit from robust planning may simply reflect an arbitrary choice between tied solutions. The main analysis uses a 20-minute target, with 15- and 30-minute targets as sensitivity checks.')
p('The contribution is a local application and comparison of established methods. Alongside the site choices, we report routing exclusions, the distribution of gains and the computational checks needed to interpret the results. The paper does not propose a new optimisation algorithm or a construction-ready investment plan.')

page();h('2. Literature review')
sub('2.1. Facility location and population coverage')
p('Church and ReVelle (1974) formulate the maximal covering location problem around a fixed number of facilities and a service-distance or travel-time limit [1]. The objective is to cover as much population as possible within that limit. This differs from asking how many facilities would be required to cover everyone. It is a useful starting point here because each of our scenarios specifies a small number of additions and an explicit time target.')
p('Our application retains the existing clinic network and optimises only the additional coverage. People already within reach of a recorded clinic do not contribute to the expansion objective in that scenario. The result is conditional on the available candidate points and the meaning assigned to coverage; a mathematically optimal location is not necessarily a feasible building site.')
sub('2.2. Location decisions under uncertainty')
p('Minimax regret measures a decision against the best outcome that could have been obtained had the scenario been known in advance. Conde (2007) applies this principle to a network location-allocation problem with uncertain demand [2]. That formulation is a methodological precedent rather than the same problem studied here: our scenarios change road speeds, while population weights remain fixed.')
p('We use absolute regret, measured in additional people covered, across three specified speeds. No scenario probabilities are assigned. This makes the decision criterion explicit but does not make it uniquely correct. A planner concerned mainly with baseline access could prefer a different solution. Our comparison among baseline-optimal ties asks whether the regret reduction requires a real sacrifice in baseline coverage or can be obtained simply by choosing another equally good plan.')
sub('2.3. Measuring access to healthcare')
p('Delamater et al. (2012) compare network and raster approaches to healthcare accessibility and examine how speed settings and population assignment affect the results [3]. Their findings show why the travel model deserves scrutiny alongside the optimisation. In this study, changing attachment from road nodes to road segments changes estimated existing coverage by more than the gain from a three-site baseline expansion.')
p('The World Health Organization\'s AccessMod framework distinguishes physical accessibility from coverage that also accounts for service capacity [4]. That distinction is important for interpreting a BHU model. A person may lie within a time threshold even if the nearby clinic lacks the resources to provide care. Our analysis addresses geographic proximity only; capacity, staffing and operating hours are not included.')
sub('2.4. Scope of the present study')
p('Taken together, this literature supports a focused comparison of additional geographic coverage and its sensitivity to travel assumptions. We apply existing location methods to the corridor, compare exact and greedy solutions, and separate baseline tie-breaking from a genuine robustness trade-off. The lower-wealth and tehsil results describe who gains under each selected plan. They are not treated as proof of fair allocation or improved health outcomes.')

page();h('3. Study area and data')
p('The study covers Model Town, Raiwind, Kot Radha Kishan, Pattoki and Kasur. It includes BHUs only, rather than every healthcare provider in the area. Of the 145 recorded clinics, 74 lie inside the study boundary and 71 in the surrounding buffer. Including the latter allows residents to reach a nearby clinic across the boundary. We treat these records as existing services, although their operation and coordinates have not been checked in the field.')
table(['Input','Representation','Important qualification'],[
['Population','WorldPop 2020; 5,624 retained 500 m cells','7,622,712 modelled people, not a current census'],
['Built-up land','ESA WorldCover 2021 class 50','Candidate screening, not land availability'],
['Roads','OSM driving network snapshot from 2026','Directed graph; observed speeds unavailable'],
['Clinics','Punjab Health Department inventory','145 fixed records; duplicates and coordinates require review'],
['Boundaries','OCHA/HDX plus OSM tehsil geometry','Mixed sources; overlapping membership resolved by first match'],
['Wealth','Meta relative wealth index at nearby tile centroids','Coarse area proxy, not household income']],[91,171,225])
p('Sources, licence acknowledgements and acquisition records are supplied with the repository [6-11]. Population is summed onto a metric grid, with cell centres used for boundary inclusion. Cells below five modelled people are excluded, removing about 160 people within the gridded boundary. Reprojection and boundary-cell treatment introduce aggregation effects; exact conservation of source population is not claimed.')
sub('3.1. Existing clinics and candidate locations')
p('There are 1,641 site records: 145 existing clinics and 1,496 new grid candidates. The one-kilometre road-attachment screen rejects ten new candidates, leaving 1,486 eligible choices. It also rejects two existing clinic attachments. Thus 1,629 site records are attached: 143 existing plus 1,486 new. The two rejected existing records remain in the fixed inventory but provide no coverage through the model. This explains the apparent two-site discrepancy; it is not a deduplication operation.')
sub('3.2. Relative wealth classification')
p('Each retained demand cell receives the RWI value of its nearest available RWI point in the metric coordinate system. Local cell-count quantiles, with cutpoints 0.056 and 0.628, define three groups. Values equal to a cutpoint remain in the lower group, so tied values can make cell counts unequal. These are not national cutoffs and are not population-weighted thirds.')
p('The lowest group contains 1,888 cells and 806,439 people, or 10.58% of retained population. No RWI values or group labels are missing in the frozen demand data. The original assignment provides no separate missing-value imputation rule; refreshed inputs would need a new check. Throughout this paper, lower wealth means this local area-level proxy, not a claim that each resident is poor.')

page();h('4. Model and methodology')
table(['Factor','Values','Interpretation'],[['New facilities','1, 3, 5','Independent cardinality budgets'],['Time target','15, 20, 30 minutes','Alternative service standards'],['Road speed','0.75, 1.00, 1.25 times baseline','Uncertainty scenarios without probabilities']],[108,157,222])
p('The design contains 27 budget-scenario cases. Each case excludes population already covered by existing clinics from the expansion objective. A cell counts once if any chosen site reaches it within the target. Exactly k new sites are selected from hypothetical candidate points, not approved parcels.')
sub('4.1. Travel time estimation')
p('Demand and site points attach to the nearest eligible road segment. Virtual nodes split travel costs by projected length, preserving direction and matching parallel/reverse arcs. Self-loop edges remain in the graph but cannot receive attachments. Straight connectors are traversed at 5 km/h; distances over 1 km are rejected. These connectors do not establish legal or physical access.')
p('For demand i, candidate j and speed multiplier s, travel time is road_seconds(i,j) / (60s) + connector_minutes(i,j). Only road time changes with s. Uniform scaling preserves road-path ordering; it does not represent spatially varying congestion or closures.')
sub('4.2. The covering model')
p('Let w<sub>iq</sub> be population in cell i not already covered by existing clinics in scenario q, and a<sub>ijq</sub> indicate whether candidate j reaches it within the target. Binary x<sub>j</sub> selects a candidate; binary y<sub>iq</sub> records its coverage. For each scenario, the model solves:')
p('Maximise G<sub>q</sub> = &#8721;<sub>i</sub> w<sub>iq</sub> y<sub>iq</sub><br/>subject to &#8721;<sub>j</sub> x<sub>j</sub> = k and y<sub>iq</sub> &#8804; &#8721;<sub>j</sub> a<sub>ijq</sub> x<sub>j</sub>. &nbsp; (1)','EquationPaper')
p('OR-Tools with SCIP solves the integer model. Greedy instead repeatedly selects the candidate with the largest remaining uncovered population gain. Both methods use the same candidates, population weights and budget.')
sub('4.3. Regret and baseline optimal ties')
p('Let G*<sub>q</sub> be the scenario optimum and G<sub>q</sub>(S) the gain from sites S. Robust planning chooses the same sites across the three speeds at a fixed target to solve:')
p('Minimise max<sub>q</sub> [G*<sub>q</sub> - G<sub>q</sub>(S)], with |S| = k. &nbsp; (2)','EquationPaper')
p('The tie-aware solve retains baseline-optimal gain within 0.00001 people, testing whether lower regret requires a sacrifice. Percentage regret is recorded, not optimised. We evaluate 27 integer, 27 greedy, nine fixed-target robust, nine tie-aware and three supplementary joint-target stress plans: 75 plans across nine scenarios, or 675 evaluations. Budget solutions need not be nested.')

page();h('5. Results');sub('5.1. Existing coverage and routing exclusions')
p('At baseline speeds, 7,496,550 of the 7,622,712 people represented in the study fall within 20 minutes of a recorded BHU: 98.34%. This high figure describes driving proximity, not the share receiving adequate care. The remaining 126,162 people fall into three distinct categories.')
n=audit['noncoverage']; uncovered=sum(n[k]['population'] for k in n if k!='covered')
table(['Reason for modelled noncoverage','Cells','People','Share'],[[label,n[key]['cells'],num(n[key]['population']),f"{100*n[key]['population']/uncovered:.1f}%"] for key,label in [('attachment_rejected','Demand attachment exceeds 1 km'),('attached_no_finite_route','Attached but no finite route to a clinic'),('finite_route_over_20','Finite route exceeds 20 minutes')]],[270,45,88,84])
p('The 88,912 people with no finite route include all 52,641 people rejected at attachment. A further 36,270 are attached but have no finite directed route to an existing clinic. Together these groups account for 70.5% of baseline noncoverage. No person is counted in two rows, and all remain in the coverage denominator. A rejected demand attachment cannot gain coverage through ordinary candidate selection under the unchanged attachment rule.')
fig('baseline_coverage.png',445,'Figure 1. Existing coverage under each service target and road-speed multiplier. Targets are policy alternatives; speed multipliers are assumptions, not observed traffic distributions.')
p('An earlier version attached points to road nodes and estimated baseline coverage at 96.52%. Attaching them along road segments raises the estimate by a net 139,141 people, compared with 19,267 added by the best three-site baseline expansion. No service changed between these versions; the estimate changed because the routing method changed. We cannot tell from these categories alone whether an uncovered area is genuinely isolated or affected by missing roads, coordinates or boundary clipping. A nearby road is not necessarily accessible from the point assigned to it [5].')

page();h('5.2. Expansion under uncertain travel speeds')
p('For three new BHUs and a 20-minute target, the robust plan reaches more additional people when travel is slow, but fewer at baseline and faster speeds. We compare it with the most robust of the baseline-optimal plans, so the result does not depend on an arbitrary choice between equally good solutions.')
table(['Road speed','Best baseline-optimal tie','Minimum worst regret'],[[label,num(record('k3_tiebreak_speed_t20',sc)['additional_population']),num(record('k3_robust_speed_t20',sc)['additional_population'])] for sc,label in [('t20_s075','0.75 times baseline'),('t20_s100','Baseline'),('t20_s125','1.25 times baseline')]],[155,166,166])
p('Additional modelled people covered beyond the existing inventory. The scenario-specific best attainable gains are approximately 57,940, 19,267 and 18,885 respectively. All numbers refer to the same three-site budget.')
fig('paper_tradeoff.png',475,'Figure 2. Additional coverage for three new BHUs. The robust plan performs better in the slow scenario and worse in the other two; neither plan is better at every speed.')
p('Worst-case regret falls from 42,042 to 10,891 people, a reduction of 74.1%. But the robust plan gives up 8,192 people of baseline gain. That is 42.5% of what three new clinics could otherwise add under baseline assumptions. The loss looks small beside the full regional population, but is substantial relative to the benefit of the expansion itself.')
p('The one-site result makes this choice especially clear. At the 20-minute target, the robust site adds no baseline coverage: its relevant demand is already covered by existing clinics at that speed. It becomes useful when travel slows. Choosing it would prioritise protection against that scenario over an immediate increase in baseline access.')

page();h('5.3. Distribution of additional coverage')
p('The model does not require a particular distribution of gains between wealth groups or tehsils. We examine that distribution after sites have been chosen. For three additions at 20 minutes and baseline speed, most of the robust plan\'s gain goes to the lower-wealth group. However, the baseline-optimal plan reaches more people in that group overall.')
table(['Measure','Best baseline tie','Robust plan'],[['Additional people','19,267','11,075'],['Lower-wealth additional people','14,735','10,683'],['Lower-wealth share of gain','76.5%','96.5%'],['Total lower-wealth group coverage','90.04%','89.54%']],[251,118,118])
p('The 96.5% share therefore needs to be read alongside the counts: the robust plan reaches about 4,052 fewer lower-wealth people at baseline speed. Its new coverage is concentrated in Kasur (7,572 people) and Pattoki (3,503). Model Town, Raiwind and Kot Radha Kishan gain no additional baseline coverage from this plan. Those figures change with the speed assumption.')
fig('paper_map.png',465,'Figure 3. Three hypothetical robust sites for the 20-minute target, with newly covered demand at baseline speed. Labels are candidate IDs; gold point size scales with the square root of population. Grey points are existing clinic records. Map projection: UTM zone 43N. Basemap boundaries: OCHA/HDX and OpenStreetMap contributors.')
p('These locations are a shortlist for further checking. The model has not established whether there is suitable land, a usable entrance, permission to build or staff to operate a clinic. Protecting coverage across different speeds also does not ensure that gains are spread evenly across the five tehsils.')

page();h('5.4. Sensitivity and algorithmic comparison')
table(['New BHUs','Target min','Best tie regret','Robust regret','Baseline gain lost'],[[r['budget'],r['threshold_min'],num(r['best_nominal_tiebreak_worst_regret']),num(r['robust_worst_regret']),num(r['reference_cost_of_robustness'])] for r in robust],[63,68,120,112,124])
p('Worst regret and baseline sacrifice in modelled people for each independent budget and fixed target. Regret is calculated against the scenario-specific optimum for the same budget. Values are rounded to the nearest person.')
p('Minimax improves on the best baseline-optimal tie in four of these nine comparisons. In the other five, a suitable baseline-optimal choice does just as well. For one addition at 15 minutes, changing to a better baseline-optimal tie reduces worst regret from 73,115 to 7,358 without losing any baseline gain. A different set of recommended sites does not, by itself, show that a trade-off was necessary.')
sub('Greedy versus integer optimisation')
p('Greedy matches the recorded optimum in 26 of 27 cases. Nine are necessarily exact one-site cases. The informative multi-site result is 17 matches in 18 cases; the largest observed gap is 0.109% of achievable gain. This is an empirical comparison, not a general guarantee or a new approximation theorem.')
sub('The large gain in Model Town')
p('At 15 minutes and speed 0.75, one site newly covers 991,982 modelled people in 241 Model Town cells. A direct matrix check reproduces this dense cluster crossing a hard threshold. The model assumes unlimited capacity: this is not a claim that one BHU could treat nearly one million people. Geographic accessibility and sufficient service availability are distinct [4].')
sub('Solver status and numerical precision')
p('All 48 integer, robust and tie-selection runs reported OPTIMAL under solver tolerances. The primary three-site robust bound gap is effectively zero. The largest saved robust/tie objective-minus-bound gap is 1.114502 modelled people in a secondary three-site joint-stress run. The scenario wrapper stores the attained objective as its bound after OPTIMAL, so those zero stored gaps are not independent raw-bound measurements. Status labels should not be read as exact arithmetic proofs. Numerical optimisation uses tolerances [12].')

page();h('6. Discussion')
p('The three-site regret reduction survives comparison with the best baseline-optimal tie, showing a real trade-off rather than an arbitrary solver choice. In five other budget-target comparisons, an appropriate baseline-optimal tie performs just as well as full minimax. Robust optimisation exposes this choice; it does not justify preferring one method in every case.')
p('A higher lower-wealth share of gain can also coexist with fewer lower-wealth people gaining access. Meanwhile, most baseline noncoverage arises from rejected attachments or a lack of finite routes. The routing revision has a larger effect than the primary expansion itself, reinforcing the importance of network representation discussed by Delamater et al. [3].')
sub('6.1. Limitations')
p('Population is from 2020, built-up land from 2021, and roads and inventory from 2026. We do not estimate current population growth, capacity, staffing, opening hours, costs, competing providers, patient choice or vehicle access. Speeds lack independent calibration. The results are not utilisation forecasts or causal estimates of health improvement.')
p('Straight connectors may cross barriers or join inaccessible carriageways. Two existing clinic attachments are rejected; other coordinate errors, collocated records, road omissions and country clipping may affect coverage. The 500 m demand grid and discrete candidate screen limit spatial precision. The RWI proxy cannot resolve household poverty. No field observation or independent route measurement is claimed.')
p('Robustness covers three speeds, not every intermediate speed, heterogeneous congestion or closures. Regret need not change monotonically with coverage. Absolute regret reflects a chosen risk preference. The budgets are independent, so a larger solution need not retain sites selected at a smaller budget.')
sub('6.2. Reproducibility')
p('The repository and reproduction archive include the code, tests, dependencies, prepared spatial data, saved travel matrix and results. The smaller review ZIP contains outputs only. From the project directory, install the requirements and run <font name="Sans">python -m src.expansion.run --replay</font> to repeat the analysis using the saved inputs. Run <font name="Sans">python -m pytest -q</font> for the tests. All 38 tests pass; the warnings concern deprecated dependency features.')
p('The <font name="Sans">--route</font> option requires the separately stored road graph. Refreshing source data may change the results and is not the same as reproducing the frozen study. File hashes identify saved inputs; line-ending changes can invalidate code fingerprints and trigger fresh solves.')
p('Verification rechecks all 75 plans and 675 gains, site mappings, regret and coverage monotonicity. A fresh-directory replay reproduces the three speed-specific optima and robust objective for three additions at 20 minutes using the saved matrix. It is not an independent road reconstruction, machine replication or field validation.')
sub('7. Conclusion')
p('For three new clinics at 20 minutes, reducing worst-case regret costs 42.5% of baseline expansion gain. In several other cases, selecting a better baseline-optimal tie avoids a sacrifice. These comparisons clarify the planning choice; they do not establish the practical suitability of the selected locations.')

page();h('References and credits')
refs=[
('1','Church, R. and ReVelle, C. (1974). The maximal covering location problem. Papers in Regional Science, 32, 101-118.','https://doi.org/10.1111/j.1435-5597.1974.tb00902.x'),
('2','Conde, E. (2007). Minmax regret location-allocation problem on a network under uncertainty. European Journal of Operational Research, 179(3), 1025-1039. Demand-uncertainty precedent; not the identical speed-scenario model used here.','https://doi.org/10.1016/j.ejor.2005.11.040'),
('3','Delamater, P. L., Messina, J. P., Shortridge, A. M. and Grady, S. C. (2012). Measuring geographic access to health care: raster and network-based methods. International Journal of Health Geographics, 11, 15.','https://doi.org/10.1186/1476-072X-11-15'),
('4','World Health Organization. AccessMod: geographic access to health care. Accessibility and capacity-aware coverage are distinct analyses.','https://www.who.int/tools/accessmod-geographic-access-to-health-care'),
('5','OSMnx documentation. Distance and nearest-edge functions.','https://osmnx.readthedocs.io/en/stable/user-reference.html#osmnx.distance.nearest_edges'),
('6','WorldPop. Population data and methods. Pakistan 2020 constrained UN-adjusted counts used here.','https://www.worldpop.org/'),
('7','Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200.','https://doi.org/10.5281/zenodo.7254221'),
('8','OpenStreetMap contributors. Road and boundary data; Open Database Licence.','https://www.openstreetmap.org/copyright'),
('9','OCHA/HDX. Pakistan administrative boundaries.','https://data.humdata.org/dataset/cod-ab-pak'),
('10','Meta/HDX. Relative Wealth Index.','https://data.humdata.org/dataset/relative-wealth-index'),
('11','Punjab Health Department. Basic Health Units directory.','https://pshealthpunjab.gov.pk/Home/BHU'),
('12','Google OR-Tools. Solver API documentation on absolute and relative optimality gap tolerances.','https://developers.google.com/optimization/service/reference/rest/v1/mathopt/solveMathOptModel')]
for n,t,url in refs:p(f'[{n}] {escape(t)} <link href="{escape(url)}" color="#245c72">Source</link>.','SmallPaper')
sub('Credits')
p('Ibrahim Haroon and Kashir Zaman','SmallPaper')
p('Attested by AI','SmallPaper')
p('Data acknowledgement: WorldPop; ESA WorldCover project 2021, containing modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium; OpenStreetMap contributors; Punjab Health Department; OCHA/HDX; Meta RWI. Source-specific reuse conditions apply. Detailed manifests and source URLs are retained in the repository.','SmallPaper')
p('The <link href="https://github.com/lolyup/TBBP" color="#245c72">research repository</link> contains the code and supporting records. The computational baseline is commit f370af2. This revision clarifies the reporting without adding new scenarios. The report has not undergone journal peer review or independent field validation.','SmallPaper')

def footer(canvas,doc):
    if doc.page == 1:
        return
    canvas.saveState();canvas.setFont('Sans',8);canvas.setFillColor(colors.HexColor('#60666a'))
    canvas.drawString(54,28,'BHU expansion | Lahore-Kasur corridor')
    canvas.drawRightString(541,28,str(doc.page-1));canvas.restoreState()

# Submission-style cover, with factual study metadata rather than journal branding.
navy=colors.HexColor('#263b68')
cover_title=ParagraphStyle('CoverTitle',fontName='SansBold',fontSize=20,leading=24,alignment=TA_CENTER,textColor=navy,spaceAfter=8)
cover_sub=ParagraphStyle('CoverSub',fontName='Sans',fontSize=13,leading=17,alignment=TA_CENTER,textColor=navy,spaceAfter=6)
cover_cell=ParagraphStyle('CoverCell',fontName='Sans',fontSize=10,leading=13.5,textColor=navy)
abstract=[item.text for item in story if isinstance(item,Paragraph) and (item.text.startswith('Where would new basic') or item.text.startswith('For three new BHUs and a 20-minute target, the robust plan reduces'))]
cover_rows=[
    ('Article type','Exploratory research study'),
    ('Authors','Ibrahim Haroon and Kashir Zaman'),
    ('Study area','Lahore-Kasur corridor, Punjab, Pakistan'),
    ('Keywords','Basic health units; facility location; geographic access; minimax regret; travel-time uncertainty'),
    ('Date','18 September 2026'),
    ('Abstract','<br/><br/>'.join(abstract)),
]
cover_table=Table([[Paragraph('<b>'+label+':</b>',cover_cell),Paragraph(value,cover_cell)] for label,value in cover_rows],colWidths=[145,342],hAlign='CENTER')
cover_table.setStyle(TableStyle([
    ('GRID',(0,0),(-1,-1),.5,colors.HexColor('#c7c7c7')),
    ('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.HexColor('#efefef'),colors.white]),
    ('VALIGN',(0,0),(-1,-1),'TOP'),
    ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
    ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
]))
story[:0]=[Spacer(1,12),Paragraph('Where Should the Next BHUs Go?',cover_title),
    Paragraph('Expansion planning in the Lahore-Kasur corridor',cover_sub),
    Paragraph('-- Research Manuscript --',cover_sub),Spacer(1,15),cover_table,PageBreak()]
pdf=OUT/'BHU_Expansion_Lahore_Kasur.pdf'
doc=SimpleDocTemplate(str(pdf),pagesize=(595.28,841.89),rightMargin=54,leftMargin=54,topMargin=48,bottomMargin=49,
    title='Where Should the Next BHUs Go?',author='Ibrahim Haroon and Kashir Zaman')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
(OUT/'BHU_Expansion_Lahore_Kasur.md').write_text('\n'.join(markdown),encoding='utf-8')
print(pdf)
