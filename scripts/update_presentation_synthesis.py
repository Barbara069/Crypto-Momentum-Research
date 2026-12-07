"""Append the four-slide research synthesis using saved results; never rerun models."""
from pathlib import Path
import csv, io, json, hashlib
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from pypdf import PdfReader, PdfWriter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf'; TABLES=ROOT/'output/tables'
SLIDES='https://docs.google.com/presentation/d/1jxA2xvry-sGBkllItqFjl2wCu-uzpyCddy36fr6U-k0/edit'
def read(name):
    with (TABLES/name).open() as f:return list(csv.DictReader(f))
def num(r,k):return float(r[k])
def pct(x, digits=2):return f'{100*float(x):.{digits}f}%'
def signed_pct(x):return f'{100*float(x):+.1f}%'
def md_table(rows):
 return '\n'.join(['| '+' | '.join(str(x).replace('\n','<br>') for x in row)+' |' for row in [rows[0],['---']*len(rows[0]),*rows[1:]]])
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyReport',fontName='Times-Roman',fontSize=10.5,leading=13,spaceAfter=7))
styles.add(ParagraphStyle(name='HeadReport',fontName='Times-Bold',fontSize=16,leading=19,spaceAfter=10))
styles.add(ParagraphStyle(name='SubReport',fontName='Times-Bold',fontSize=11.5,leading=14,spaceAfter=6))
styles.add(ParagraphStyle(name='CellReport',fontName='Times-Roman',fontSize=9,leading=11))
def p(t):return Paragraph(t,styles['BodyReport'])
def h(t):return Paragraph(t,styles['HeadReport'])
def sub(t):return Paragraph(t,styles['SubReport'])
def table(rows,widths,highlights=()):
    t=Table([[Paragraph(escape(str(x)).replace('\n','<br/>'),styles['CellReport']) for x in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
    commands=[('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6ebdd')),('LINEBELOW',(0,0),(-1,0),.7,colors.black),('LINEBELOW',(0,-1),(-1,-1),.5,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f5f2')])]
    for col,row in highlights:commands.append(('BACKGROUND',(col,row),(col,row),colors.HexColor('#dceacb')))
    t.setStyle(TableStyle(commands));return t
rule=read('Rule_Strategies_Metrics_and_IC.csv')
models=read('All_Model_Holding_Weight_Refresh_Results.csv')
ic=read('ML_All_Horizons_IC_Summary.csv')
exits=read('Weekday_Exit_All_Strategies.csv')
anchors=read('Weekday_Exit_Anchor_Comparison.csv')
assert len([r for r in rule if r['stage']=='test'])==2976
assert len(models)==336 and len(exits)==1512
assert len({r['setting_id'] for r in exits})==108
order=['Linear Regression','Ridge','LASSO','Decision Tree','Random Forest','XGBoost','LightGBM']
weights=['EW','MOM','IVOL','VW_WEEKLY']
weekly={(r['model'],r['weight']):r for r in models if r['target_horizon']=='W1'}
assert all(r['status']=='COMPLETE' for r in weekly.values())

story=[]
story += [h('G.1 Rule Strategies: Timing, Direction and Weighting'),p('This synthesis consolidates Barbara\'s four presentation slides (14-17) into the written report. It uses the saved results, without refitting models or changing selections. BTC buy-and-hold remains the benchmark.'),sub('What I tested'),p('<b>2,976 rule combinations</b> = 124 J/S/K timings x 4 weights x 2 directions x 3 constructions. The constructions are cross-sectional tails of 10% or 20%, and time-series momentum. The same combinations are evaluated in train, validation and test; stage rows are not additional strategies.'),p('<b>J</b> is the past-return lookback used to rank coins; <b>S</b> is the extra skip; <b>K</b> is the holding/rebalance interval. Momentum buys winners and shorts losers; reversal does the opposite. Candidate lists refresh monthly. Weights are equal (EW), signal strength (MOM), inverse volatility (IVOL), or lagged weekly market cap (VW).'),sub('Highest test Sharpe within each displayed cross-sectional group')]
rows=[['Unit','EW','MOM','IVOL','VW']]
for unit,label in [('D','Days'),('W','Weeks'),('M','Months')]:
    cells=[label]
    for w in weights:
        pool=[r for r in rule if r['stage']=='test' and r['strategy']=='CSM' and r['unit']==unit and r['weight']==w and r['status']=='COMPLETE']
        r=max(pool,key=lambda r:num(r,'sharpe'))
        direction='Momentum' if num(r,'direction')>0 else 'Reversal'
        cells.append(f"J{num(r,'J'):g}/S{num(r,'S'):g}/K{num(r,'K'):g}; {direction}; tails {100*num(r,'tail'):g}%\nSharpe {num(r,'sharpe'):.2f}; IC {num(r,'rank_IC'):.3f}\nCAGR {signed_pct(r['CAGR'])}; MDD {signed_pct(r['max_drawdown'])}")
    rows.append(cells)
rule_rows=rows
story += [table(rule_rows,[48,117,117,117,117]),Spacer(1,10),p('<b>Finding.</b> Weekly EW momentum J1/S1/K8 has Sharpe 2.38, CAGR 55.9% and maximum drawdown -14.7%, but only twelve complete holding cycles. Winners differ across daily, weekly and monthly groups: timing, direction and weighting interact. These descriptive test leaders do not replace validation-selected strategies.'),p('<b>Return basis.</b> This table uses gross reference-price portfolio returns. IC is the rank correlation with subsequent holding-period returns; higher gross returns alone do not establish a robust premium.'),PageBreak()]

story += [h('G.2 Machine Learning: Forecasts to Portfolios'),p('<b>336 combinations</b> = 7 model families x 12 prediction/holding horizons x 4 weights. There are 312 complete paths and 24 missing-held-quote failures. All 28 one-week model/weight paths below are complete.'),p('<b>5 + 2 + 2 years:</b> train 13 Nov 2017-13 Nov 2022; validation 13 Nov 2022-13 Nov 2024; test 13 Nov 2024-13 Nov 2026 (UTC, end excluded). Eight lagged inputs feed forecasts of future ranks; buy the top 10%, short the bottom 10%, then allocate weights.'),p('<b>Eight inputs:</b> 1-, 3-, 12- and 26-week returns (four trend horizons); 60-day daily-return volatility (risk); log 30-day median volume (liquidity); log weekly market cap (size); and four-week market-cap change.'),sub('One-week equal-weight results: same test window')]
rows=[['Model','Cum%','CAGR%','MDD%','Sharpe','IC'],['BTC Benchmark','-18.9','-9.9','-53.1','-0.02','-']]
aliases={'Linear Regression':'Linear','Decision Tree':'Tree','Random Forest':'Forest'}
for m in order:
 r=weekly[m,'EW'];i=next(x for x in ic if x['model']==m and x['horizon']=='W1')
 rows.append([aliases.get(m,m),f"{100*num(r,'gross'):.1f}",f"{100*num(r,'CAGR'):.1f}",f"{100*num(r,'max_drawdown'):.1f}",f"{num(r,'sharpe'):.2f}",f"{num(i,'mean_IC'):.3f}"])
model_rows=rows
story += [table(model_rows,[116,80,80,80,80,80]),Spacer(1,9),sub('One-week Sharpe by weighting')]
rows=[['Model','EW','MOM','IVOL','VW']];high=[]
for k,m in enumerate(order,1):
 vals=[num(weekly[m,w],'sharpe') for w in weights];rows.append([aliases.get(m,m)]+[f'{v:.2f}' for v in vals]);high.append((1+vals.index(max(vals)),k))
weight_rows=rows
story += [table(weight_rows,[156,90,90,90,90],high),Spacer(1,8),p('<b>Finding.</b> XGBoost has the highest EW Sharpe (1.54); LightGBM slightly leads growth (54.3% CAGR). Random Forest has the highest forecast IC (0.130). EW leads six of seven families; Decision Tree instead favors MOM (Sharpe 1.32 vs 1.03). These are gross results.'),p('<b>Interpretation and extension.</b> Simpler allocations may avoid magnifying noisy scores and concentration; that mechanism is not established here. MOM/IVOL/VW are heuristic rules, not Markowitz optimizers. Next compare capped allocations and weights shrunk toward EW, with the shrinkage selected on validation. See DeMiguel, Garlappi &amp; Uppal (RFS, 2009), doi:10.1093/rfs/hhm075.'),PageBreak()]

families=[('Partial profit + trailing',81,'Sell 25% at +2/3/4R; manage remainder with a trailing stop.'),('Fixed stop + full target',9,'3 initial stops (1/2/3R) x 3 targets (+2/3/4R); exit all on first trigger.'),('Trailing only',9,'Stop 1/2/3R; activate at +2R; trailing gap 1.5/2.5/3.5 volatility units.'),('Entry-price protection',2,'Start with 2R stop; move stop to entry after +1R or +2R.'),('Indicator exit',2,'Adverse MA20 crossing or MACD reversal; retain 2R stop.'),('Time exit',2,'Close at 7 or 14 days; retain 2R stop.'),('Stop only',1,'Exit at -2R; no profit target.'),('Early 50% + tightening',1,'Sell half at +2R; trail after +1.5R and tighten on indicator weakness.'),('Baseline',1,'No extra price exit; scheduled portfolio rebalancing only.')]
story += [h('G.3 Execution Research: What Makes 1,512 Paths?'),p('<b>2 signals x 108 exit settings x 7 rebalance weekdays = 1,512 completed paths.</b> The nine families classify the 108 settings; they are not an additional multiplier.'),sub('Two signal books'),p('<b>Random Forest / EW:</b> forecast next-week ranks, buy top 10% and short bottom 10%, equal weights within each side. <b>Blend / EW + BTC gate:</b> 75% momentum plus 25% low-volatility score, equal weights, with entry allowed when Bitcoin\'s 28-day return is positive.'),sub('Nine exit families and their settings'),table([['Family','Count','Trigger / execution rule']]+[[a,b,c] for a,b,c in families],[135,40,341]),Spacer(1,8),p('<b>Why 81 partial-profit settings?</b> Three initial stop distances x three partial-profit thresholds x three trailing activation thresholds x three trailing distances. The fraction sold is 25%.'),p('<b>Entry tests:</b> raw/risk-adjusted momentum, Bitcoin trend votes, and individual-coin MA20/RSI confirmations (long: above MA20, RSI 50-75; short: below MA20, RSI 25-50). <b>Sizing:</b> EW/MOM/IVOL/VW. <b>Portfolio:</b> 10% drawdown cash brake for 14 days and seven-day re-entry cooldown. These additional experiments and triple-barrier filtering are separate from the 1,512-path count.'),p('<b>R is an entry-fixed volatility unit, not a fixed percentage or portfolio rebalance symbol:</b> clip(28-day daily volatility x sqrt(7), 3%, 12%). A long entered at $100 with 1R = 5% has a -2R reference stop at $90, +2R gain at $110 and +3R target at $115. Known-close triggers execute at the next close; gaps can exceed stops.'),PageBreak()]

ids=['BASE','STOP_ONLY','FIXED_S2_T3','TRAIL_S2_D2.5','GRID_S2_P3_A2_D2.5','BREAKEVEN_1','BREAKEVEN_2','MA20','MACD','TIME7','TIME14','EARLY50']
labels=['Baseline: scheduled rebalance','Stop at a 2R loss','Stop -2R; take all profit +3R','2R stop + volatility trailing','Take 25% at +3R; trail the rest','Move stop to entry after +1R','Move stop to entry after +2R','20-day average reversal exit','MACD reversal exit','Close at age 7 days','Close at age 14 days','Take 50% at +2R; tighter trail']
rows=[['Exit rule','Annual return','Maximum drawdown']]
for id,label in zip(ids,labels):
 r=next(r for r in exits if r['signal']=='RF EW' and r['weekday']=='Sunday' and r['setting_id']==id)
 rows.append([label,pct(r['CAGR']),pct(r['max_drawdown'])])
exit_rows=rows
story += [h('G.4 Selected Exit-Rule Results: Return vs. Drawdown'),p('This is a same-signal, same-calendar comparison from the execution grid: Random Forest, EW, Sunday signal calendar, same dates and assumed fees; only exit rules change. It is not a ranking of all 1,512 paths. Test window: 13 Nov 2024-13 Nov 2026.'),table(exit_rows,[316,100,100],[(1,2),(2,8)]),Spacer(1,10),p('<b>Simple protection helped:</b> the 2R stop raises CAGR from 30.02% to 37.96% and reduces maximum drawdown from -36.54% to -28.00%. The MA20 exit offers the shallowest drawdown displayed (-16.96%), at a lower 27.38% CAGR.'),p('<b>Taking profits early can remove upside:</b> selling 50% at +2R with tighter trailing leaves 6.62% CAGR. The separate triple-barrier meta-filter reduces CAGR from 35.17% to 26.07% under the matched assumption. This is evidence against that filter in this experiment, not a rejection of all triple-barrier methods.'),p('<b>Full-grid leaders differ:</b> highest observed CAGR is RF Wednesday with no additional price exit (42.31%; Sharpe 1.20; MDD -45.85%). Highest observed Sharpe is the Saturday blend/BTC-gated trailing rule (3R initial stop, 3.5-volatility trailing gap): Sharpe 1.38, CAGR 20.54%, MDD -11.37%. Descriptive historical leaders are not newly validated selections.'),p('<b>Execution basis:</b> illustrative returns after fixed one-way fees of 10 bp for rank <=20, 30 bp otherwise/unknown; no funding or borrow. CMC prices are reference closes, not verified executable fills. The reported 730-day gross strategy/model results and these fee-assumed execution results must not be compared as identical return definitions.'),p('<b>Overall conclusion:</b> horizon, weighting and exit design affect different parts of performance. Better ranking does not guarantee better allocation; stronger protection can sacrifice return. Retain BTC as the benchmark and test new execution choices against an unchanged same-calendar baseline.')]

# A single rounded representation drives both the PDFs and README.
snapshot={'source_slides':SLIDES,'slide_numbers':[14,15,16,17],
 'rule_grid':{'basis':'gross','rows':rule_rows},
 'ML_equal_weight':{'basis':'gross','rows':model_rows},
 'ML_weighting_Sharpe':{'basis':'gross','rows':weight_rows},
 'exit_families':{'rows':[['Family','Settings','Description']]+[[a,b,c] for a,b,c in families]},
 'selected_exit_results':{'basis':'after assumed fees; no funding/borrow','signal':'RF EW','weekday':'Sunday','rows':exit_rows}}
(TABLES/'Presentation_Synthesis_Tables.json').write_text(json.dumps(snapshot,indent=2)+'\n')
readme_section = f"""### 1.7 Four-slide results: tables and explanations

These tables reproduce the results shown on my [research slides 14-17]({SLIDES}), using the same labels and displayed precision. The underlying CSVs retain full precision. The complete report contains the same tables in **Appendix G, pages 65-68**; the short overview includes the same four-page synthesis.

#### 1.7.1 Formation strategies: 2,976 combinations (slide 14)

**124 J/S/K timings × 4 weights × 2 directions × 3 constructions = 2,976 combinations.** The three constructions are cross-sectional tails of 10% or 20%, and time-series momentum. Train/validation/test are evaluations of the same grid, not three times as many distinct strategies.

- **J = lookback:** the past-return window used to rank coins. **S = skip:** the gap after the lookback. **K = holding / main rebalancing interval.** In the weekly row, J1/S1/K8 means look back one week, skip one week and hold eight weeks.
- **Momentum:** long winners, short losers. **Reversal:** long losers, short winners, at the tail percentage printed in each cell.
- **Rows = J/S/K time units; columns = portfolio weights.** EW = equal weight; MOM = signal strength; IVOL = inverse volatility; VW = latest available weekly market cap. The historical candidate universe refreshes monthly.

**Gross results; each cell is the highest observed test Sharpe within that cross-sectional unit/weight group.** These are descriptive historical leaders, not new validation selections.

{md_table(rule_rows)}

**Finding:** Weekly EW momentum J1/S1/K8 has Sharpe **2.38**, CAGR **55.9%** and MDD **-14.7%**, based on only twelve complete holding cycles. Daily and monthly winners use different directions and settings. Timing and weighting matter together; no single combination dominates every horizon.

#### 1.7.2 Prediction and weighting: 336 ML combinations (slide 15)

**7 model families × 12 prediction/holding horizons × 4 weights = 336 combinations** (312 complete, 24 missing-held-quote failures). All 28 one-week model/weight cases displayed below completed.

**5 + 2 + 2:** train 13 Nov 2017-13 Nov 2022; validation 13 Nov 2022-13 Nov 2024; test 13 Nov 2024-13 Nov 2026 (UTC, end excluded).

**8 lagged market features → Predict ranks → Choose long / short → Allocate weights.**

- **1-week return:** recent price momentum.
- **3-week return:** short-term price trend.
- **12-week return:** medium-term price trend.
- **26-week return:** longer-term price trend.
- **60-day volatility:** variability of daily returns.
- **Log 30-day median volume:** trading liquidity.
- **Log weekly market cap:** coin size.
- **4-week market-cap change:** change in size.

The model predicts next-week relative ranks, not calibrated percentage returns. Buy the top 10%, short the bottom 10%, then apply the weight rule. Tree = Decision Tree; Forest = Random Forest; Linear = Linear Regression. Direction and weights are construction rules, not additional model features.

**Equal-weight results — gross; BTC buy-and-hold is the benchmark.** Cum% is the full test-period cumulative return; CAGR% is annualized; MDD% is the largest peak-to-trough loss. Sharpe uses daily mean/std × sqrt(365), without subtracting a risk-free rate. IC is mean weekly cross-sectional Spearman rank correlation; it is not applicable to BTC.

{md_table(model_rows)}

**Weekly models: Sharpe by weighting — gross.**

{md_table(weight_rows)}

**Finding:** XGBoost has the highest EW Sharpe (**1.54**); LightGBM slightly leads cumulative return (**138.1%**) and CAGR (**54.3%**). Forest has the highest IC (**0.130**). Better ranking and better trading performance are different questions.

**Why does EW lead six of seven models?** Simpler weights may limit noisy allocations and concentration. This is a hypothesis, not an established cause; EW does not always maximize return. Tree is the exception: MOM Sharpe **1.32**, versus **1.03** for EW. Our alternative weights are heuristic rules, **not Markowitz optimization**. Proposed extension: test concentration caps and shrink weights toward EW, selecting those parameters on validation. Reference: [DeMiguel, Garlappi and Uppal, RFS (2009)](https://doi.org/10.1093/rfs/hhm075).

#### 1.7.3 Entry, sizing and execution: 1,512 paths (slide 16)

**108 exit settings in nine families × 2 signal books × 7 weekdays = 1,512 complete paths.** Families are categories of the settings, not another multiplier.

- **Signal A:** Random Forest predicts next-week ranks; long top 10%, short bottom 10%; equal weight within each side.
- **Signal B:** 75% momentum + 25% low-volatility blend, equal weighted; allow entry when BTC's 28-day return is positive.
- **Execution:** compare Monday-Sunday weekly signal calendars, trade at the following close; monthly candidate-universe lock.

{md_table(snapshot['exit_families']['rows'])}

**81 partial + trailing settings** = 3 stop distances × 3 partial-profit thresholds × 3 trailing activation thresholds × 3 trailing distances. On the slide, dynamic stops combine **9 + 2 = 11**; partial exits combine **81 + 1 = 82**; trend/time exits combine **2 + 2 = 4**. Together with fixed stop-only (1), full profit exits (9), and baseline (1), these total **108**.

**Additional tests, separate from the 1,512:** entry signals (raw/risk-adjusted momentum and Bitcoin trend votes); coin confirmation (long above MA20 with RSI 50-75, short below MA20 with RSI 25-50); four weighting rules; a 10% portfolio drawdown brake followed by 14 days in cash; seven-day re-entry cooldown; and triple-barrier trade filtering.

#### 1.7.4 Selected exit-rule results: return vs. drawdown (slide 17)

**Same Random Forest, equal weights and rebalance day; only exits change.** This illustration uses the Sunday calendar and Nov 2024-Nov 2026 window. It is **not** the ranking of all 1,512 paths. Returns below include fixed assumed trading fees; they are distinct from the gross results above.

{md_table(exit_rows)}

**Main findings:**

- A **2R stop** improves return and drawdown: **37.96% annual return**, **-28.00% MDD**, versus baseline **30.02%** and **-36.54%**.
- The **MA20 exit** offers the shallowest drawdown shown (**-16.96%**) but lower annual return (**27.38%**).
- **Early 50% profit-taking** leaves **6.62%** annual return: protection can sacrifice upside.
- In a **separate matched triple-barrier experiment**, the trade filter lowers CAGR **35.17% → 26.07%**. That result concerns the filter, not every use of triple barriers.

**What is R?** Here R is a volatility risk unit fixed at entry: clip(28-day daily volatility × sqrt(7), 3%, 12%). For a long entered at $100 with 1R = 5%, a -2R stop is $90, a +2R gain is $110, and a +3R target is $115. This use of R differs from the portfolio-rebalance symbol elsewhere in the notebook. Triggers execute next close; gaps may exceed stops, and entry-price protection does not cover fees.

**Basis and selection:** one-way fee assumptions are 10 bp for rank ≤20 and 30 bp otherwise/unknown, excluding funding and borrowing. These are CMC reference-price simulations, not verified executable fills. Validation-selected strategies remain separately identified in the earlier report; descriptive historical grid winners and the same-calendar exit comparison do not replace them. Full-grid highest CAGR is RF Wednesday baseline (**42.31%**); highest Sharpe is the Saturday blend/BTC-gated trailing rule (**1.38**, CAGR **20.54%**, MDD **-11.37%**).

Rebuild the report synthesis and this README section from saved CSVs with `python scripts/update_presentation_synthesis.py`. It performs no fitting or API requests. [Shared rounded table export](output/tables/Presentation_Synthesis_Tables.json).

"""
readme=ROOT/'README.md';text=readme.read_text();start=text.index('### 1.7 ');end=text.index('## 2. Reports, notebooks and full results',start)
readme.write_text(text[:start]+readme_section+text[end:])

# Preserve every existing page; append an explicitly numbered synthesis.
def append(name):
 path=OUT/name;reader=PdfReader(path)
 # Replace this script's own four-page synthesis on repeat runs.
 if len(reader.pages)>=4 and 'G.1 Rule Strategies:' in (reader.pages[-4].extract_text() or ''):
  base=PdfWriter();base.append(reader,pages=(0,len(reader.pages)-4));buf0=io.BytesIO();base.write(buf0);buf0.seek(0);reader=PdfReader(buf0)
 original=len(reader.pages)
 buf=io.BytesIO();doc=SimpleDocTemplate(buf,pagesize=(612,792),leftMargin=48,rightMargin=48,topMargin=45,bottomMargin=43)
 def footer(c,doc):
  c.setFont('Times-Roman',8);c.drawString(48,26,'Crypto Momentum | Four-Slide Research Synthesis | 7 December 2026');c.drawRightString(564,26,str(original+doc.page))
 doc.build(story.copy(),onFirstPage=footer,onLaterPages=footer)
 add=PdfReader(buf);assert len(add.pages)==4,len(add.pages)
 writer=PdfWriter();writer.append(reader);writer.append(add,outline_item='G. Four-Slide Research Synthesis')
 temp=path.with_suffix('.updated.pdf');writer.write(temp)
 check=PdfReader(temp)
 assert len(check.pages)==original+4
 assert all(a.get_contents().get_data()==b.get_contents().get_data() for a,b in zip(reader.pages,check.pages))
 temp.replace(path)
 return original,original+len(add.pages)
updated={n:append(n) for n in ['Crypto_Momentum_Research_Summary.pdf','Presentation_Overview.pdf']}
evidence=json.loads((OUT/'report_evidence.json').read_text())
evidence['complete_report_pages']=updated['Crypto_Momentum_Research_Summary.pdf'][1]
evidence['overview_pages']=updated['Presentation_Overview.pdf'][1]
evidence['presentation_synthesis']={'date':'2026-12-07','source_slides':SLIDES,'slide_numbers':[14,15,16,17],'pages_added_each':4,'rule_combinations':2976,'ML_combinations':336,'execution_paths':1512,'models_refit':False,'prior_pages_preserved':True,'slide_rounding_synchronized':True,'shared_table_export':'output/tables/Presentation_Synthesis_Tables.json','sources':[str(p.relative_to(ROOT)) for p in [TABLES/'Rule_Strategies_Metrics_and_IC.csv',TABLES/'All_Model_Holding_Weight_Refresh_Results.csv',TABLES/'ML_All_Horizons_IC_Summary.csv',TABLES/'Weekday_Exit_All_Strategies.csv']]}
evidence['presentation_synthesis']['validation']={name:{'prior_pages_unchanged':counts[0],'new_pages':4,'total_pages':counts[1],'content_streams_preserved':True} for name,counts in updated.items()}
evidence['presentation_synthesis']['source_sha256']={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in evidence['presentation_synthesis']['sources']}
evidence['presentation_synthesis']['table_sha256']=hashlib.sha256((TABLES/'Presentation_Synthesis_Tables.json').read_bytes()).hexdigest()
for name in updated:evidence.setdefault('sha256',{})[name]=hashlib.sha256((OUT/name).read_bytes()).hexdigest()
(OUT/'report_evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps(updated))
