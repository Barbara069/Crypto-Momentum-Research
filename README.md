# Crypto Momentum Research

> **Latest data update — December5,2026:** completed CMC candles through December4. Frozen-model replay, not pre-logged paper/live performance. The taxonomy audit found RLUSD/U missing from the old stablecoin list; original-rule and repaired-universe diagnostic results are reported separately. See Research Chapter23 and Data Section6.

**BTC buy-and-hold is the benchmark.** Latest extension: fixed costs, 108 exit settings across all seven weekly close weekdays (Notebook Chapter 22). This repository contains the latest monthly-refresh-only notebooks, saved results and numbered PDF reports.

## 1. Short report

### 1.1 Research question

Does ranking crypto winners versus losers earn a return premium, which formation/skip/holding periods matter, and do combined signals improve the ranking? We compare fixed momentum/reversal rules with seven predictive models, then examine market exposure, drawdown, turnover and feature importance.

### 1.2 Data and evaluation

- **Sources:** CoinMarketCap (CMC) daily USD reference close and aggregate 24-hour USD volume; weekly historical market caps. These are vendor reference prices, not exchange execution prices.
- **Universe:** historical top-100 candidates refreshed **monthly**, followed by documented stablecoin/wrapped-duplicate exclusions and price/history/liquidity checks. Monthly candidate refresh is separate from portfolio holding and rebalancing.
- **Availability:** weekly caps use an assumed two-day lag and eight-day expiry, with no current-cap fallback. Eligibility includes 182 positive-volume observations, 60-day volatility, 30 positive-volume days, a trailing 30-day median volume of at least $100,000, and at least 20 eligible coins.
- **Chronological split:** train **2017-11-13–2022-11-13**; validation **2022-11-13–2024-11-13**; test **2024-11-13–2026-11-13**, UTC and end excluded. The inspected history is **retrospective**, not a pristine unseen test.

### 1.3 Strategies and models

- **Fixed rules:** 124 daily, weekly and calendar-month combinations of formation **J**, extra skip **S** and holding **K**. Cross-sectional momentum ranks coins against each other; time-series momentum follows each coin's own return sign. Reversal independently simulates the opposite direction.
- **Construction:** equal weight (EW), momentum-strength weight (MOM), inverse-volatility weight (IVOL) and available weekly-market-cap weight (VW). Cross-sectional portfolios initially allocate 50% of net asset value (NAV) long and 50% short. Main rebalancing uses **R=K**; additional controls fix **K=4 weeks** with **R=1 or 2 weeks**, or freeze an initial static basket.
- **Models:** Linear Regression, Ridge, LASSO, Decision Tree, Random Forest, XGBoost and LightGBM. Each predicts a future cross-sectional rank at one of 12 horizons using lagged 1/3/12/26-week returns, 60-day volatility, log30-day volume, logweekly cap and four-week cap change. Models have simultaneous lookbacks rather than a single scalar J.
- **Scope:** 2,976 rule test paths +336 model constructions +64 overlapping cohorts +32 static controls = **3,408 test constructions**. The combined train/validation/test export contains **9,360 rows**. Fitting and hyperparameter selection use train/validation; reported test leaders do not replace frozen choices.

### 1.4 Results against BTC

The following results use the **same two-year test**. All returns are **gross**. The seven model rows predict one-week ranks, rebalance weekly, use equal weights within the top/bottom 10% tails, and update candidate membership monthly. The fixed-rule lock is a different strategy: cross-sectional reversal with **J=8W, S=1W, K=R=2W**, 10% tails and weekly-cap weights.

| Strategy / model | Cumulative gross return | Annualized CAGR | Maximum drawdown |
|---|---:|---:|---:|
| BTC buy-and-hold | -18.89% | -9.94% | -53.06% |
| Monthly fixed-rule validation lock | +26.72% | +12.57% | -32.43% |
| Linear Regression | +76.26% | +32.76% | -30.87% |
| Ridge | +76.55% | +32.87% | -32.00% |
| LASSO | +50.04% | +22.49% | -27.16% |
| Decision Tree | +64.04% | +28.08% | -19.69% |
| Random Forest | +90.96% | +38.19% | -35.17% |
| XGBoost | +137.88% | +54.23% | -26.02% |
| LightGBM | +138.12% | +54.31% | -21.63% |

![Weekly models compared with the BTC benchmark](output/figures/weekly_models_vs_btc.png)

- **The monthly fixed-rule validation lock returned +26.72%**, with 12.57% CAGR and −32.43% maximum drawdown.
- **Random Forest was the weekly validation-selected family**, returning +90.96% in the inspected test. LightGBM and XGBoost returned about +138%, but their larger test returns do not justify replacing the validation choice.
- **BTC returned −18.89%.** It is a directional long-only benchmark; long–short model returns must also be judged by exposure, volatility, drawdown and trading requirements.

### 1.5 Regressions and feature importance

- Portfolio returns are regressed on BTC returns with an intercept and heteroskedasticity- and autocorrelation-consistent (HAC) uncertainty. **BTC beta measures market exposure; alpha is the conditional intercept.** Neither equals a model's feature importance.
- No primary weekly model's positive alpha passes the seven-family correction. Six model construction rows pass the narrower 336-path monthly-only alpha correction, but configurations are correlated, long holdings have few independent cycles, and retrospectively narrowing the scope is not fresh confirmation.
- **Permutation importance (PI)** shuffles a feature across coins within validation dates while holding the fitted model fixed, measuring the decline in rank information coefficient (IC; Spearman correlation) and increase in rank MSE. The full export covers all eight features for all 84 model/target fits.
- For weekly Random Forest, the largest observed PI contributions are **weekly market cap, three-week return and trading volume**. These are predictive model-reliance diagnostics, not causal factors or established return premia.
- Native linear coefficients, Decision Tree/Random Forest mean decrease in impurity (**MDI**) and XGBoost/LightGBM gain are also retained. Local Interpretable Model-agnostic Explanations (**LIME**) and SHapley Additive exPlanations (**SHAP**) were not run.

![Random Forest validation permutation importance](output/figures/random_forest_feature_importance.png)

*Error bars show permutation-repeat standard deviation, not confidence intervals. A larger IC drop means greater fitted reliance, not higher trading profit.*

### 1.6 Conclusions and limitations

- **A general robust pure-momentum premium is not established.** Performance depends on horizon, weighting and construction; multivariate models combine momentum with size, liquidity and volatility information.
- Missing historical constituents, delisting/migration continuity, original numeric vintage and executable short borrowing remain unverified. **Q** means a missing held quote stopped a path—not zero return or proof of bankruptcy. **X** means exhausted NAV. Failed outcomes are not fabricated or silently repaired.
- Baseline rule/model returns precede fees, spread, slippage, financing and borrow costs. Later execution extensions separately report returns after fixed assumed fees, excluding funding/borrow; those are not verified executable returns. Coin-level IVOL weighting is distinct from portfolio-level risk scaling.
- The next step is to resolve coverage/terminal-quote and execution gaps, freeze a genuinely later evaluation, and assess cost and crash sensitivity. Gross reference-price returns are not established executable alpha.

### 1.7 Four-slide results: tables and explanations

These tables reproduce the results shown on my [research slides 14-17](https://docs.google.com/presentation/d/1jxA2xvry-sGBkllItqFjl2wCu-uzpyCddy36fr6U-k0/edit), using the same labels and displayed precision. The underlying CSVs retain full precision. The complete report contains the same tables in **Appendix G, pages 65-68**; the short overview includes the same four-page synthesis.

#### 1.7.1 Formation strategies: 2,976 combinations (slide 14)

**124 J/S/K timings × 4 weights × 2 directions × 3 constructions = 2,976 combinations.** The three constructions are cross-sectional tails of 10% or 20%, and time-series momentum. Train/validation/test are evaluations of the same grid, not three times as many distinct strategies.

- **J = lookback:** the past-return window used to rank coins. **S = skip:** the gap after the lookback. **K = holding / main rebalancing interval.** In the weekly row, J1/S1/K8 means look back one week, skip one week and hold eight weeks.
- **Momentum:** long winners, short losers. **Reversal:** long losers, short winners, at the tail percentage printed in each cell.
- **Rows = J/S/K time units; columns = portfolio weights.** EW = equal weight; MOM = signal strength; IVOL = inverse volatility; VW = latest available weekly market cap. The historical candidate universe refreshes monthly.

**Gross results; each cell is the highest observed test Sharpe within that cross-sectional unit/weight group.** These are descriptive historical leaders, not new validation selections.

| Unit | EW | MOM | IVOL | VW |
| --- | --- | --- | --- | --- |
| Days | J1/S0/K5; Momentum; tails 10%<br>Sharpe 1.22; IC -0.002<br>CAGR +42.3%; MDD -23.4% | J3/S1/K3; Reversal; tails 20%<br>Sharpe 0.91; IC 0.010<br>CAGR +58.9%; MDD -49.6% | J1/S0/K5; Momentum; tails 10%<br>Sharpe 0.98; IC -0.002<br>CAGR +27.0%; MDD -27.9% | J1/S1/K3; Reversal; tails 10%<br>Sharpe 0.78; IC 0.018<br>CAGR +24.8%; MDD -32.2% |
| Weeks | J1/S1/K8; Momentum; tails 20%<br>Sharpe 2.38; IC 0.125<br>CAGR +55.9%; MDD -14.7% | J1/S1/K8; Momentum; tails 20%<br>Sharpe 1.62; IC 0.125<br>CAGR +40.8%; MDD -21.6% | J1/S1/K8; Momentum; tails 20%<br>Sharpe 2.05; IC 0.125<br>CAGR +58.8%; MDD -15.5% | J2/S0/K2; Momentum; tails 20%<br>Sharpe 1.63; IC 0.043<br>CAGR +52.9%; MDD -19.4% |
| Months | J6/S0/K3; Reversal; tails 10%<br>Sharpe 1.43; IC -0.011<br>CAGR +66.1%; MDD -29.5% | J6/S1/K1; Reversal; tails 10%<br>Sharpe 1.28; IC -0.055<br>CAGR +89.6%; MDD -37.9% | J6/S0/K3; Reversal; tails 10%<br>Sharpe 1.12; IC -0.011<br>CAGR +43.6%; MDD -30.6% | J12/S0/K1; Momentum; tails 10%<br>Sharpe 1.10; IC 0.115<br>CAGR +40.2%; MDD -29.0% |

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

| Model | Cum% | CAGR% | MDD% | Sharpe | IC |
| --- | --- | --- | --- | --- | --- |
| BTC Benchmark | -18.9 | -9.9 | -53.1 | -0.02 | - |
| Linear | 76.3 | 32.8 | -30.9 | 1.09 | 0.092 |
| Ridge | 76.6 | 32.9 | -32.0 | 1.09 | 0.091 |
| LASSO | 50.0 | 22.5 | -27.2 | 0.86 | 0.085 |
| Tree | 64.0 | 28.1 | -19.7 | 1.03 | 0.090 |
| Forest | 91.0 | 38.2 | -35.2 | 1.16 | 0.130 |
| XGBoost | 137.9 | 54.2 | -26.0 | 1.54 | 0.125 |
| LightGBM | 138.1 | 54.3 | -21.6 | 1.53 | 0.127 |

**Weekly models: Sharpe by weighting — gross.**

| Model | EW | MOM | IVOL | VW |
| --- | --- | --- | --- | --- |
| Linear | 1.09 | 0.89 | 0.78 | 0.54 |
| Ridge | 1.09 | 0.89 | 0.79 | 0.54 |
| LASSO | 0.86 | 0.61 | 0.56 | 0.27 |
| Tree | 1.03 | 1.32 | 0.69 | -0.27 |
| Forest | 1.16 | 1.06 | 1.01 | 0.87 |
| XGBoost | 1.54 | 1.33 | 1.47 | 0.82 |
| LightGBM | 1.53 | 1.32 | 1.42 | 1.16 |

**Finding:** XGBoost has the highest EW Sharpe (**1.54**); LightGBM slightly leads cumulative return (**138.1%**) and CAGR (**54.3%**). Forest has the highest IC (**0.130**). Better ranking and better trading performance are different questions.

**Why does EW lead six of seven models?** Simpler weights may limit noisy allocations and concentration. This is a hypothesis, not an established cause; EW does not always maximize return. Tree is the exception: MOM Sharpe **1.32**, versus **1.03** for EW. Our alternative weights are heuristic rules, **not Markowitz optimization**. Proposed extension: test concentration caps and shrink weights toward EW, selecting those parameters on validation. Reference: [DeMiguel, Garlappi and Uppal, RFS (2009)](https://doi.org/10.1093/rfs/hhm075).

#### 1.7.3 Entry, sizing and execution: 1,512 paths (slide 16)

**108 exit settings in nine families × 2 signal books × 7 weekdays = 1,512 complete paths.** Families are categories of the settings, not another multiplier.

- **Signal A:** Random Forest predicts next-week ranks; long top 10%, short bottom 10%; equal weight within each side.
- **Signal B:** 75% momentum + 25% low-volatility blend, equal weighted; allow entry when BTC's 28-day return is positive.
- **Execution:** compare Monday-Sunday weekly signal calendars, trade at the following close; monthly candidate-universe lock.

| Family | Settings | Description |
| --- | --- | --- |
| Partial profit + trailing | 81 | Sell 25% at +2/3/4R; manage remainder with a trailing stop. |
| Fixed stop + full target | 9 | 3 initial stops (1/2/3R) x 3 targets (+2/3/4R); exit all on first trigger. |
| Trailing only | 9 | Stop 1/2/3R; activate at +2R; trailing gap 1.5/2.5/3.5 volatility units. |
| Entry-price protection | 2 | Start with 2R stop; move stop to entry after +1R or +2R. |
| Indicator exit | 2 | Adverse MA20 crossing or MACD reversal; retain 2R stop. |
| Time exit | 2 | Close at 7 or 14 days; retain 2R stop. |
| Stop only | 1 | Exit at -2R; no profit target. |
| Early 50% + tightening | 1 | Sell half at +2R; trail after +1.5R and tighten on indicator weakness. |
| Baseline | 1 | No extra price exit; scheduled portfolio rebalancing only. |

**81 partial + trailing settings** = 3 stop distances × 3 partial-profit thresholds × 3 trailing activation thresholds × 3 trailing distances. On the slide, dynamic stops combine **9 + 2 = 11**; partial exits combine **81 + 1 = 82**; trend/time exits combine **2 + 2 = 4**. Together with fixed stop-only (1), full profit exits (9), and baseline (1), these total **108**.

**Additional tests, separate from the 1,512:** entry signals (raw/risk-adjusted momentum and Bitcoin trend votes); coin confirmation (long above MA20 with RSI 50-75, short below MA20 with RSI 25-50); four weighting rules; a 10% portfolio drawdown brake followed by 14 days in cash; seven-day re-entry cooldown; and triple-barrier trade filtering.

#### 1.7.4 Selected exit-rule results: return vs. drawdown (slide 17)

**Same Random Forest, equal weights and rebalance day; only exits change.** This illustration uses the Sunday calendar and Nov 2024-Nov 2026 window. It is **not** the ranking of all 1,512 paths. Returns below include fixed assumed trading fees; they are distinct from the gross results above.

| Exit rule | Annual return | Maximum drawdown |
| --- | --- | --- |
| Baseline: scheduled rebalance | 30.02% | -36.54% |
| Stop at a 2R loss | 37.96% | -28.00% |
| Stop -2R; take all profit +3R | 22.60% | -29.21% |
| 2R stop + volatility trailing | 29.85% | -28.51% |
| Take 25% at +3R; trail the rest | 24.89% | -28.35% |
| Move stop to entry after +1R | 20.98% | -29.44% |
| Move stop to entry after +2R | 35.56% | -27.92% |
| 20-day average reversal exit | 27.38% | -16.96% |
| MACD reversal exit | 30.23% | -27.03% |
| Close at age 7 days | 0.23% | -32.79% |
| Close at age 14 days | 12.80% | -33.58% |
| Take 50% at +2R; tighter trail | 6.62% | -30.39% |

**Main findings:**

- A **2R stop** improves return and drawdown: **37.96% annual return**, **-28.00% MDD**, versus baseline **30.02%** and **-36.54%**.
- The **MA20 exit** offers the shallowest drawdown shown (**-16.96%**) but lower annual return (**27.38%**).
- **Early 50% profit-taking** leaves **6.62%** annual return: protection can sacrifice upside.
- In a **separate matched triple-barrier experiment**, the trade filter lowers CAGR **35.17% → 26.07%**. That result concerns the filter, not every use of triple barriers.

**What is R?** Here R is a volatility risk unit fixed at entry: clip(28-day daily volatility × sqrt(7), 3%, 12%). For a long entered at $100 with 1R = 5%, a -2R stop is $90, a +2R gain is $110, and a +3R target is $115. This use of R differs from the portfolio-rebalance symbol elsewhere in the notebook. Triggers execute next close; gaps may exceed stops, and entry-price protection does not cover fees.

**Basis and selection:** one-way fee assumptions are 10 bp for rank ≤20 and 30 bp otherwise/unknown, excluding funding and borrowing. These are CMC reference-price simulations, not verified executable fills. Validation-selected strategies remain separately identified in the earlier report; descriptive historical grid winners and the same-calendar exit comparison do not replace them. Full-grid highest CAGR is RF Wednesday baseline (**42.31%**); highest Sharpe is the Saturday blend/BTC-gated trailing rule (**1.38**, CAGR **20.54%**, MDD **-11.37%**).

Rebuild the report synthesis and this README section from saved CSVs with `python scripts/update_presentation_synthesis.py`. It performs no fitting or API requests. [Shared rounded table export](output/tables/Presentation_Synthesis_Tables.json).

## 2. Reports, notebooks and full results

- [Complete numbered report](output/pdf/Crypto_Momentum_Research_Summary.pdf)
- [Short numbered overview](output/pdf/Presentation_Overview.pdf)
- [Full numbered results appendix](output/pdf/Full_JSK_Results_Appendix.pdf)
- [01 — Data import, validation and audit](01_CMC_Data_Pipeline.ipynb)
- [02 — Strategies, models, regressions and results](02_CMC_Momentum_Research.ipynb)
- [Complete results CSV](output/tables/Comprehensive_All_Results.csv)
- [Feature importance for all models and targets](output/tables/All_Model_Feature_Importance.csv)
- [Workflow and methods](Workflow_Plan.md)

PDF sections use **1–10**, with model subsections **7.1–7.7**. Appendices **A–F** organize full J/S/K tables, model constructions, cohort/static controls, BTC regressions, feature importance and fitted settings. Soft heatmaps and per-column red outlines are descriptive comparisons; they do not represent significance or validation selection.

## 3. Run locally

1. Use Python 3.13 and install dependencies with `python -m pip install -r requirements.txt`.
2. Read the [local data requirements](data/README.md). Raw CMC caches, validated market panels and runtime checkpoints are deliberately **not committed**; full execution requires restoring or rebuilding the dated inputs. Saved notebook outputs and exported results can be read without them.
3. Run notebook **01**, then **02**, from the **repository root**, each with a fresh kernel. No enclosing project folder is required. Each notebook contains its own code; neither executes the other.

No API keys, local credentials, raw market-data caches, fitted model binaries or LaTeX sources are included.

## 5. Trading extension: weekday, IC and risk rules

Chapter 18 separates setup, IC, close-only execution, weekday/entry-exit experiments, forward evaluation and graphics. Universe refresh remains monthly; BTC buy-and-hold remains the benchmark.

- RF/EW Wednesday-close gross CAGR **52.01%** versus Sunday **38.42%**. Paired HAC p=0.366, corrected p=1.000: Wednesday superiority is unproven.
- Wednesday RF signal IC **0.1209**; annual full-L1 traded NAV **26.37x**. Full-risk overlay gross CAGR **8.56%**, MDD **-7.20%**; hypothetical fee CAGR **5.21%**. Risk controls trade return for exposure/risk reduction.
- Added 744 rule IC rows, 448 weekday paths, 120 entry/exit paths and eight fixed-capital two-engine comparisons. Missing execution paths remain flagged, never filled as zero returns.
- Entry controls use SMA20/RSI14; exits separately test volatility-based stops/targets/trails, time exits, BTC gates and a portfolio brake. All execute at the next close, allowing gaps.
- Fee sensitivities use 0/0, 5/15, 10/30 and 25/75 one-way bps by rank group. These are assumptions, not measured executable net alpha. No funding/borrow is manufactured.
- The new engine adds a full day of membership/cap-information lag and first-calendar wait: compare weekdays within the new study, not against legacy boundary paths.
- Purged nested walk-forward remains retrospective. A frozen 26-week future protocol is **NOT_STARTED_AWAITING_NEW_UNSEEN_DATA**; earliest Wednesday-close execution is December 3, 2026 at 00:00 UTC, subject to fresh validated inputs. No automated task or orders are created.

![Weekday comparison](output/figures/Trading_Weekday_Comparison.png)

![Entry and exit ablations](output/figures/Trading_Entry_Exit_Ablations.png)

- [All baseline metrics plus turnover](output/tables/All_Strategies_Extended_Metrics.csv)
- [All rule J/S/K signal IC](output/tables/Rule_All_JSK_Signal_IC.csv)
- [Weekday results and IC](output/tables/Weekday_All_Models_Weights_and_IC.csv)
- [Paired Wednesday checks](output/tables/Wednesday_vs_Sunday_Paired_Checks.csv)
- [Entry/exit metrics and IC](output/tables/Trading_Entry_Exit_Strategy_Metrics_and_IC.csv)
- [Frozen prospective protocol](output/tables/Prospective_Frozen_Protocol.json)

## 6. Dynamic exit controls

Research Notebook Chapter 19 adds 80 matched exploratory paths: two fixed signals, five exit controls, two weekdays and four fee scenarios. Stops use prior-close signals and next-close execution, not intraday fills. Initial R is fixed; trailing protection ratchets only favorably. Partial profit-taking halves the target once per entry episode and does not immediately refill it.

For Wednesday RF/EW, dynamic trailing changes gross CAGR from 52.01% to 43.14%, gross maximum drawdown from -45.16% to -35.41%, and annual traded NAV from 26.37x to 41.46x. Assumed-fee CAGR falls from 42.31% to 29.93%. Fixed 2R/3R exits worsen gross drawdown to -51.15%. Partial profit-taking reduces drawdown further but cuts assumed-fee CAGR to 19.08%. More controls are not automatically better.

**The frozen prospective protocol is unchanged.** These historical comparisons do not create a new unseen test or select a replacement model.

![Dynamic exit comparison](output/figures/Dynamic_Exit_Comparison.png)

- [All 80 dynamic-exit paths](output/tables/Dynamic_Exit_Strategy_Comparison.csv)
- [Matched baseline differences](output/tables/Dynamic_Exit_Matched_Deltas.csv)
- [Stop-price audit](output/tables/Dynamic_Exit_Stop_Audit.csv)
- [Partial exit events](output/tables/Dynamic_Partial_Exit_Events.csv)

## 7. Triple-barrier meta-label experiment

Chapter 20 trains an L2 logistic entry filter on expanding out-of-fold primary RF predictions, with train-only transforms and a fixed 0.50 probability cutoff. Labels use +3R / -2R / 7 days, previous-close triggers and following-close exits. Both comparison arms have the same barriers; rejected trades stay cash. Same-close rollovers are netted before trading costs.

**Do not adopt this version:** Wednesday test assumed-fee CAGR falls from 29.43% to 17.04%; Sunday falls from 35.17% to 26.07%. Test AUC is 0.56-0.58, but validation AUC is only 0.51-0.52. The filter accepts about 99% of shorts and only 31-32% of longs, creating about -30% average net exposure; reduced gross exposure does not reduce portfolio volatility here. This is a failed/limited entry-filter experiment, not a replacement for the baseline. The frozen forward protocol is unchanged.

![Matched triple-barrier filter comparison](output/figures/Triple_Barrier_Filter_Comparison.png)

- [OOF leakage audit](output/tables/Triple_Barrier_OOF_Audit.csv)
- [Probability metrics and event IC](output/tables/Triple_Barrier_Prediction_Metrics.csv)
- [All 32 portfolio paths](output/tables/Triple_Barrier_Portfolio_Comparison.csv)
- [Long/short acceptance](output/tables/Triple_Barrier_Side_Acceptance.csv)
- [Paired HAC comparisons](output/tables/Triple_Barrier_Paired_Differences.csv)

## 8. Delayed profit-taking and sensitivity

Chapter 21 tests the requested +3R/25% sale, +2R latched trailing activation and 2.5x volatility distance. The full declared grid has 27 settings plus four controls, two signals, two close weekdays and four fee scenarios: 496 complete paths. Initial stop and signal/risk budget stay fixed. Trailing stays active after first activation; previous chapters retain their original current-PnL semantics and outputs.

Wednesday RF requested-rule gross CAGR is 30.20%, gross MDD -50.17%, assumed-fee CAGR 18.91%; no-exit baseline is 52.01%, -45.16%, 42.31%. Wednesday blend requested-rule assumed-fee CAGR is 10.37% versus baseline 13.82%. No Wednesday grid cell beats its baseline assumed-fee CAGR; only 2/27 Sunday RF cells do. None establishes a significant positive improvement after the 480-comparison correction. The requested rule is retained as an experiment, not adopted. The frozen prospective protocol is unchanged.

![Requested and anchor exit rules](output/figures/Delayed_Profit_Anchor_Comparison.png)

- [All 496 sensitivity paths](output/tables/Delayed_Profit_All_Sensitivity.csv)
- [Sensitivity ranges and improvement counts](output/tables/Delayed_Profit_Sensitivity_Summary.csv)
- [Anchor comparisons](output/tables/Delayed_Profit_Anchor_Comparison.csv)
- [Requested partial exits](output/tables/Delayed_Profit_Requested_Partials.csv)

## 9. Fixed-cost exit and weekday sensitivity

No new cost sensitivity: one 10/30bps one-way schedule. Chapter 22 runs 108 stop/target/trailing/entry-price protection/MA/MACD/time-exit settings x two signals x seven close weekdays = 1,512 complete paths. All output returns include the single assumed fee schedule; cumulative returns have an explicit after-fee alias.

RF baseline CAGR by close day: Monday 32.9%, Tuesday 40.6%, Wednesday 42.3%, Thursday 10.0%, Friday 14.9%, Saturday 40.3%, Sunday 30.0%. Wednesday has the highest RF baseline CAGR but worse drawdown than Tuesday/Saturday. The requested delayed25 RF exit instead peaks on Sunday; Blend+BTC gate baseline peaks on Saturday. No positive Wednesday advantage survives the 132-comparison correction across the predeclared anchors.

Saturday RF entry-price protection trades 40.34% CAGR / -38.50% MDD for 38.10% / -29.74%, with higher turnover. It is an exploratory risk trade-off, not a replacement winner. The frozen forward protocol is unchanged.

- [All seven-day baseline results](output/tables/Weekday_Exit_Baseline_All_Days.csv)
- [All 1,512 paths](output/tables/Weekday_Exit_All_Strategies.csv)
- [Anchor comparisons](output/tables/Weekday_Exit_Anchor_Comparison.csv)
- [Sensitivity by day](output/tables/Weekday_Exit_Sensitivity_By_Day.csv)
- [Strategy-family summaries](output/tables/Weekday_Exit_Family_Summary.csv)
- [Paired weekday inference](output/tables/Weekday_Exit_Calendar_Paired_Checks.csv)
- RF full catalog: [1](output/figures/Weekday_Exit_Full_RF_1.png), [2](output/figures/Weekday_Exit_Full_RF_2.png), [3](output/figures/Weekday_Exit_Full_RF_3.png)
- Blend full catalog: [1](output/figures/Weekday_Exit_Full_Blend_1.png), [2](output/figures/Weekday_Exit_Full_Blend_2.png), [3](output/figures/Weekday_Exit_Full_Blend_3.png)

![RF all-weekday anchor comparison](output/figures/Weekday_Exit_Anchors_RF.png)

Sunday RF stop-only is a second retrospective candidate: 37.96% CAGR / -28.00% MDD versus same-day baseline 30.02% / -36.54%, with higher turnover. This was found during the 108-rule search, not validated as a replacement.

## 10. Latest Bitcoin decline: December5 data refresh

BTC fell 22.95% over December3-4 on CMC closes (-23.81% from November30 close through December4). No incomplete December5 candle is used. Nineteen fixed-rule paths were replayed, including three separately labeled taxonomy diagnostics; no new model fit or parameter search.

- Historical RF Wednesday: +0.96% over December3-4; historical Sunday: -0.08%.
- November30-frozen RF Wednesday cold-start: +0.56%, with longs -7.46pp, shorts +8.21pp and assumed costs -0.19pp.
- BTC-gated full-risk and Blend versions stayed cash; the lagged gate has been off since October21. The new Sunday primary was waiting for its next calendar date, not successfully timing the crash.
- No pre-decline prediction log was found in this project. These are retrospective fixed-model reference-price replays, not live performance. Borrow, funding and executable prices remain unverified.
- **Taxonomy audit failure:** frozen exclusions miss CMC-tagged RLUSD/U. Removing them diagnostically gives historical RF Wednesday +1.01%, Sunday -0.66%; the November30-frozen Wednesday replay remains +0.56%. This is not a retroactive model upgrade.
- Daily-close stops can overshoot badly: the Sunday BTC stop exited at -30.54% position return after a gap through its reference threshold.

![Latest decline replay](output/figures/Latest_CMC_Decline_Performance.png)

- [Window comparison](output/tables/Latest_CMC_Decline_Window_Comparison.csv)
- [Long/short daily attribution](output/tables/Latest_CMC_Strategy_Daily_Ledger.csv)
- [Current replay holdings](output/tables/Latest_CMC_Current_Holdings.csv)
- [Taxonomy gaps](output/tables/Latest_CMC_Taxonomy_Gaps.csv)
- [Separate taxonomy diagnostic](output/tables/Latest_CMC_Taxonomy_Repair_Comparison.csv)
- [Data refresh manifest](output/tables/Latest_CMC_Data_Refresh_Manifest.json)
- [Audit and limitations](output/tables/Latest_CMC_Decline_Audit.json)
