# CMC-Only Crypto Momentum: Monthly Refresh

## Active artifacts
- `01_CMC_Data_Pipeline.ipynb`: CMC cached raw inputs, historical monthly candidate construction, validation, liquidity/availability and early-history feasibility audits.
- `02_CMC_Momentum_Research.ipynb`: inline engine, train/validation/test, monthly strategy lock, all J/S/K combinations, risk/turnover, BTC and factor regressions, seven predictive models, importance and full result matrices.

## Data and dates
- CMC daily USD reference Close and aggregate 24-hour USD volume. CMC weekly market caps only, assumed two-day lag and eight-day expiry, no fallback.
- Monthly historical top-100 candidate refresh, then documented stablecoin/wrapped exclusions; no rank-101 backfill. Monthly refresh is separate from holding K and portfolio rebalance R.
- Train 2017-11-13 to 2022-11-13; validation to 2024-11-13; test to 2026-11-13. UTC, right-open. Retrospective 5+2+2; early-history extension remains feasibility only.
- Original source caches are preserved for provenance. Missing quotes/constituents remain audited, not bankruptcy labels or zeros.

## Tests retained
- 124 timings: D J1/3/5, S0/1, K1/3/5/10; W J1/2/3/4/8/12/26, S0/1, K1/2/4/8/12; calendar M J1/3/6/9/12, S0/1, K1/3/6.
- CSM tails10/20%, TSM own-sign; independently simulated momentum/reversal; EW/MOM/IVOL/VW_WEEKLY. 2,976 rule test paths.
- Linear/Ridge/LASSO/Decision Tree/Random Forest/XGBoost/LightGBM, each with12 forward targets, four weights:336 test constructions. Eight simultaneous lagged features; no fictitious scalar ML J.
- Fixed K4W with R1W/R2W sleeves:64; static initial baskets:32. Total3,408 test constructions and9,360 stage/result rows.
- BTC buy-and-hold benchmark. All gross; costs and portfolio scaling deferred pending historical/execution gates.
- Validation-only within-date PI, native standardized coefficients/MDI/gain; LIME/SHAP not run. HAC/blocks and correction scopes explicit.

## Presentation
- Soft heatmaps and one thin unfilled red outline for best complete value down each column. BTC and Q/X/C excluded; first displayed tie.
- Complete report and appendix under output/pdf; all retained results under output/tables. Two active notebooks only.


## Compact report layout
The complete report is now 49 pages (12-page overview +37-page appendix), down from91, with all numerical result cells retained. Narrow J/S/K and model/control tables are paired; ordinary prose flows without section-per-page breaks. Notebook code and results are unchanged by this formatting revision.
