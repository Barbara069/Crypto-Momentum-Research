# Crypto Momentum Research

Monthly-refresh-only crypto momentum research using CoinMarketCap (CMC) data. **BTC buy-and-hold is the benchmark.**

## Start here

- [Complete report — 49 pages](Crypto_Momentum_CMC_Only_5_2_2/output/pdf/Crypto_Momentum_Research_Summary.pdf)
- [Short overview — 12 pages](Crypto_Momentum_CMC_Only_5_2_2/output/pdf/Presentation_Overview.pdf)
- [Full numerical appendix — 37 pages](Crypto_Momentum_CMC_Only_5_2_2/output/pdf/Full_JSK_Results_Appendix.pdf)
- [01 — Data import, validation and audit](Crypto_Momentum_CMC_Only_5_2_2/01_CMC_Data_Pipeline.ipynb)
- [02 — Strategies, models, regressions and results](Crypto_Momentum_CMC_Only_5_2_2/02_CMC_Momentum_Research.ipynb)
- [Complete results CSV](Crypto_Momentum_CMC_Only_5_2_2/output/tables/Comprehensive_All_Results.csv)
- [Workflow and methods](Crypto_Momentum_CMC_Only_5_2_2/Workflow_Plan.md)

## What is tested

- Historical **monthly top-100 candidate refresh**, followed by documented stablecoin/wrapped-duplicate exclusions and eligibility checks. Other universe-refresh schedules are excluded from the active study.
- CMC daily USD reference close and aggregate 24-hour USD volume; weekly historical market caps with an assumed two-day availability lag and eight-day expiry. Monthly refresh is separate from portfolio rebalancing and holding periods.
- 124 daily/weekly/calendar-month formation (**J**), extra skip (**S**) and holding (**K**) combinations. Cross-sectional and time-series momentum/reversal; equal weight, momentum-strength, inverse-volatility and weekly-market-cap weights.
- Linear Regression, Ridge, LASSO, Decision Tree, Random Forest, XGBoost and LightGBM; each trained for 12 forward target horizons using eight lagged features. Static baskets and K4W/R1W or R2W overlapping cohorts are included.
- **3,408 test constructions:** 2,976 rule paths + 336 model paths + 64 cohort paths + 32 static controls. The combined CSV has **9,360 train/validation/test result rows**.
- Validation permutation importance, native standardized coefficients/tree impurity/boosting gain, and full weekly portfolio/BTC regressions with HAC uncertainty. LIME and SHAP were not run.

## Dates and interpretation

| Stage | UTC interval, end excluded |
|---|---|
| Train | 2017-11-13 to 2022-11-13 |
| Validation | 2022-11-13 to 2024-11-13 |
| Test | 2024-11-13 to 2026-11-13 |

- The history has been inspected: these are **retrospective**, coverage-conditional results, not a pristine unseen test.
- Returns are **gross reference-price simulations**, before trading costs, spread, financing or borrow. Historical universe completeness, delisting/migration continuity and executable shortability remain unverified.
- **Q** means a missing held quote stopped the path; it is neither zero return nor proof of bankruptcy. **X** means exhausted NAV. Missing outcomes are not filled with fabricated returns.
- Report percentages differ from CSV decimal units. CAGR is annualized; cumulative return spans the full test. Red outlines mark the best complete value in each column, excluding BTC and unavailable paths; they are descriptive, not validation selection or significance.

## Run locally

1. Use Python 3.13 and install the environment with `python -m pip install -r requirements.txt`.
2. Read the [data requirements](Crypto_Momentum_CMC_Only_5_2_2/data/README.md). Raw CMC caches, validated market panels and runtime checkpoints are deliberately **not committed**. They must be restored or rebuilt before full execution; the saved notebook outputs and result tables can be read without them.
3. Set the working directory to `Crypto_Momentum_CMC_Only_5_2_2/` and run notebook **01**, then notebook **02**, each from a fresh kernel. Each notebook contains its own code; neither executes the other.
4. To rebuild the PDF, compile each `.tex` twice using `pdflatex` in `output/pdf/`. Save the summary PDF as `Presentation_Overview.pdf`, then combine it with `Full_JSK_Results_Appendix.pdf` to produce the complete `Crypto_Momentum_Research_Summary.pdf`. The LaTeX sources compile the separate parts; the complete report is the merged PDF.

No API keys, local credentials, raw market-data caches or fitted model binaries are included.
