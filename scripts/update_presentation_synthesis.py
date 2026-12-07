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
def pct(x):return f'{100*float(x):.2f}%'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyReport',fontName='Times-Roman',fontSize=10.5,leading=13,spaceAfter=7))
styles.add(ParagraphStyle(name='HeadReport',fontName='Times-Bold',fontSize=16,leading=19,spaceAfter=10))
styles.add(ParagraphStyle(name='SubReport',fontName='Times-Bold',fontSize=11.5,leading=14,spaceAfter=6))
styles.add(ParagraphStyle(name='CellReport',fontName='Times-Roman',fontSize=9,leading=11))
def p(t):return Paragraph(t,styles['BodyReport'])
def h(t):return Paragraph(t,styles['HeadReport'])
def sub(t):return Paragraph(t,styles['SubReport'])
def table(rows,widths,highlights=()):
    t=Table([[Paragraph(escape(str(x)),styles['CellReport']) for x in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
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
        cells.append(f"J{num(r,'J'):g}/S{num(r,'S'):g}/K{num(r,'K'):g}; {direction}; tails {100*num(r,'tail'):g}%\nSharpe {num(r,'sharpe'):.2f}; IC {num(r,'rank_IC'):.3f}\nCAGR {pct(r['CAGR'])}; MDD {pct(r['max_drawdown'])}")
    rows.append(cells)
story += [table(rows,[48,117,117,117,117]),Spacer(1,10),p('<b>Finding.</b> Weekly EW momentum J1/S1/K8 has Sharpe 2.38, CAGR 55.9% and maximum drawdown -14.7%, but only twelve complete holding cycles. Winners differ across daily, weekly and monthly groups: timing, direction and weighting interact. These descriptive test leaders do not replace validation-selected strategies.'),p('<b>Return basis.</b> This table uses gross reference-price portfolio returns. IC is the rank correlation with subsequent holding-period returns; higher gross returns alone do not establish a robust premium.'),PageBreak()]

story += [h('G.2 Machine Learning: Forecasts to Portfolios'),p('<b>336 combinations</b> = 7 model families x 12 prediction/holding horizons x 4 weights. There are 312 complete paths and 24 missing-held-quote failures. All 28 one-week model/weight paths below are complete.'),p('<b>5 + 2 + 2 years:</b> train 13 Nov 2017-13 Nov 2022; validation 13 Nov 2022-13 Nov 2024; test 13 Nov 2024-13 Nov 2026 (UTC, end excluded). Eight lagged inputs feed forecasts of future ranks; buy the top 10%, short the bottom 10%, then allocate weights.'),p('<b>Eight inputs:</b> 1-, 3-, 12- and 26-week returns (four trend horizons); 60-day daily-return volatility (risk); log 30-day median volume (liquidity); log weekly market cap (size); and four-week market-cap change.'),sub('One-week equal-weight results: same test window')]
rows=[['Model','Cum. return','CAGR','MDD','Sharpe','Rank IC'],['BTC','-18.89%','-9.94%','-53.06%','-0.02','N/A']]
for m in order:
 r=weekly[m,'EW'];i=next(x for x in ic if x['model']==m and x['horizon']=='W1')
 rows.append([m,pct(r['gross']),pct(r['CAGR']),pct(r['max_drawdown']),f"{num(r,'sharpe'):.2f}",f"{num(i,'mean_IC'):.3f}"])
story += [table(rows,[116,80,80,80,80,80]),Spacer(1,9),sub('One-week Sharpe by weighting')]
rows=[['Model','EW','MOM','IVOL','VW']];high=[]
for k,m in enumerate(order,1):
 vals=[num(weekly[m,w],'sharpe') for w in weights];rows.append([m]+[f'{v:.2f}' for v in vals]);high.append((1+vals.index(max(vals)),k))
story += [table(rows,[156,90,90,90,90],high),Spacer(1,8),p('<b>Finding.</b> XGBoost has the highest EW Sharpe (1.54); LightGBM slightly leads growth (54.3% CAGR). Random Forest has the highest forecast IC (0.130). EW leads six of seven families; Decision Tree instead favors MOM (Sharpe 1.32 vs 1.03). These are gross results.'),p('<b>Interpretation and extension.</b> Simpler allocations may avoid magnifying noisy scores and concentration; that mechanism is not established here. MOM/IVOL/VW are heuristic rules, not Markowitz optimizers. Next compare capped allocations and weights shrunk toward EW, with the shrinkage selected on validation. See DeMiguel, Garlappi &amp; Uppal (RFS, 2009), doi:10.1093/rfs/hhm075.'),PageBreak()]

families=[('Partial profit + trailing',81,'Sell 25% at +2/3/4R; manage remainder with a trailing stop.'),('Fixed stop + full target',9,'3 initial stops (1/2/3R) x 3 targets (+2/3/4R); exit all on first trigger.'),('Trailing only',9,'Stop 1/2/3R; activate at +2R; trailing gap 1.5/2.5/3.5 volatility units.'),('Entry-price protection',2,'Start with 2R stop; move stop to entry after +1R or +2R.'),('Indicator exit',2,'Adverse MA20 crossing or MACD reversal; retain 2R stop.'),('Time exit',2,'Close at 7 or 14 days; retain 2R stop.'),('Stop only',1,'Exit at -2R; no profit target.'),('Early 50% + tightening',1,'Sell half at +2R; trail after +1.5R and tighten on indicator weakness.'),('Baseline',1,'No extra price exit; scheduled portfolio rebalancing only.')]
story += [h('G.3 Execution Research: What Makes 1,512 Paths?'),p('<b>2 signals x 108 exit settings x 7 rebalance weekdays = 1,512 completed paths.</b> The nine families classify the 108 settings; they are not an additional multiplier.'),sub('Two signal books'),p('<b>Random Forest / EW:</b> forecast next-week ranks, buy top 10% and short bottom 10%, equal weights within each side. <b>Blend / EW + BTC gate:</b> 75% momentum plus 25% low-volatility score, equal weights, with entry allowed when Bitcoin\'s 28-day return is positive.'),sub('Nine exit families and their settings'),table([['Family','Count','Trigger / execution rule']]+[[a,b,c] for a,b,c in families],[135,40,341]),Spacer(1,8),p('<b>Why 81 partial-profit settings?</b> Three initial stop distances x three partial-profit thresholds x three trailing activation thresholds x three trailing distances. The fraction sold is 25%.'),p('<b>Entry tests:</b> raw/risk-adjusted momentum, Bitcoin trend votes, and individual-coin MA20/RSI confirmations (long: above MA20, RSI 50-75; short: below MA20, RSI 25-50). <b>Sizing:</b> EW/MOM/IVOL/VW. <b>Portfolio:</b> 10% drawdown cash brake for 14 days and seven-day re-entry cooldown. These additional experiments and triple-barrier filtering are separate from the 1,512-path count.'),p('<b>R is an entry-fixed volatility unit, not a fixed percentage or portfolio rebalance symbol:</b> clip(28-day daily volatility x sqrt(7), 3%, 12%). A long entered at $100 with 1R = 5% has a -2R reference stop at $90, +2R gain at $110 and +3R target at $115. Known-close triggers execute at the next close; gaps can exceed stops.'),PageBreak()]

ids=['BASE','STOP_ONLY','FIXED_S2_T3','TRAIL_S2_D2.5','GRID_S2_P3_A2_D2.5','BREAKEVEN_1','BREAKEVEN_2','MA20','MACD','TIME7','TIME14','EARLY50']
labels=['Scheduled rebalance only','Stop at -2R','Stop -2R / full target +3R','2R stop + volatility trailing','Sell 25% at +3R; trail remainder','Move stop to entry after +1R','Move stop to entry after +2R','20-day moving-average exit','MACD reversal exit','Maximum age 7 days','Maximum age 14 days','Sell 50% at +2R; tighter trailing']
rows=[['Exit rule','Annual return','Maximum drawdown']]
for id,label in zip(ids,labels):
 r=next(r for r in exits if r['signal']=='RF EW' and r['weekday']=='Sunday' and r['setting_id']==id)
 rows.append([label,pct(r['CAGR']),pct(r['max_drawdown'])])
story += [h('G.4 Selected Exit Results: Return vs. Protection'),p('This is a same-signal, same-calendar comparison from the execution grid: Random Forest, EW, Sunday signal calendar, same dates and assumed fees; only exit rules change. It is not a ranking of all 1,512 paths. Test window: 13 Nov 2024-13 Nov 2026.'),table(rows,[316,100,100],[(1,2),(2,8)]),Spacer(1,10),p('<b>Simple protection helped:</b> the 2R stop raises CAGR from 30.02% to 37.96% and reduces maximum drawdown from -36.54% to -28.00%. The MA20 exit offers the shallowest drawdown displayed (-16.96%), at a lower 27.38% CAGR.'),p('<b>Taking profits early can remove upside:</b> selling 50% at +2R with tighter trailing leaves 6.62% CAGR. The separate triple-barrier meta-filter reduces CAGR from 35.17% to 26.07% under the matched assumption. This is evidence against that filter in this experiment, not a rejection of all triple-barrier methods.'),p('<b>Full-grid leaders differ:</b> highest observed CAGR is RF Wednesday with no additional price exit (42.31%; Sharpe 1.20; MDD -45.85%). Highest observed Sharpe is the Saturday blend/BTC-gated trailing rule (3R initial stop, 3.5-volatility trailing gap): Sharpe 1.38, CAGR 20.54%, MDD -11.37%. Descriptive historical leaders are not newly validated selections.'),p('<b>Execution basis:</b> illustrative returns after fixed one-way fees of 10 bp for rank <=20, 30 bp otherwise/unknown; no funding or borrow. CMC prices are reference closes, not verified executable fills. The reported 730-day gross strategy/model results and these fee-assumed execution results must not be compared as identical return definitions.'),p('<b>Overall conclusion:</b> horizon, weighting and exit design affect different parts of performance. Better ranking does not guarantee better allocation; stronger protection can sacrifice return. Retain BTC as the benchmark and test new execution choices against an unchanged same-calendar baseline.')]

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
 temp=path.with_suffix('.updated.pdf');writer.write(temp);temp.replace(path)
 return original,original+len(add.pages)
updated={n:append(n) for n in ['Crypto_Momentum_Research_Summary.pdf','Presentation_Overview.pdf']}
evidence=json.loads((OUT/'report_evidence.json').read_text())
evidence['complete_report_pages']=updated['Crypto_Momentum_Research_Summary.pdf'][1]
evidence['overview_pages']=updated['Presentation_Overview.pdf'][1]
evidence['presentation_synthesis']={'date':'2026-12-07','source_slides':SLIDES,'slide_numbers':[14,15,16,17],'pages_added_each':4,'rule_combinations':2976,'ML_combinations':336,'execution_paths':1512,'models_refit':False,'prior_pages_preserved':True,'sources':[str(p.relative_to(ROOT)) for p in [TABLES/'Rule_Strategies_Metrics_and_IC.csv',TABLES/'All_Model_Holding_Weight_Refresh_Results.csv',TABLES/'ML_All_Horizons_IC_Summary.csv',TABLES/'Weekday_Exit_All_Strategies.csv']]}
for name in updated:evidence.setdefault('sha256',{})[name]=hashlib.sha256((OUT/name).read_bytes()).hexdigest()
(OUT/'report_evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps(updated))
