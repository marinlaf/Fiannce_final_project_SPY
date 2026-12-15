# SPY Trading Strategies

This Finance for Data Science project tests whether information available at the SPY close can identify elevated risk of a loss greater than 3% over the next five trading sessions. The model measures the return from the next open to the fifth subsequent close. The final backtest uses the forecast to adjust SPY exposure at the next open and compares the result with buy-and-hold, a moving-average crossover and a binary risk rule.

## Read the notebooks in order

| Notebook | What it covers |
| --- | --- |
| [01 EDA](Notebooks/01_EDA.ipynb) | SPY price history, return distributions, autocorrelation, volatility clustering, trend, volume and intraday range. Also screens volatility indices, Treasury yields, credit spreads and policy rates, and audits inflation and industrial-production data. |
| [02 Model development](Notebooks/02_Model_Development.ipynb) | Daily-direction models, SPY feature groups, five-session downside classification, external feature groups, the frozen Random Forest and XGBoost comparison, and development of the exposure rule. |
| [03 Final trading strategy](Notebooks/03_Final_Trading_Strategy.ipynb) | The original final notebook, copied byte for byte. It contains the frozen model evaluation, next-open backtest and transaction-cost sensitivity. |

## Main findings

- Large SPY returns clustered in stress periods. Signed-return autocorrelation was weaker, and none of the pooled daily-direction classifiers beat the training-majority benchmark on accuracy.
- The compact market-stress input set uses current and two lagged daily returns, five-session relative volume, 252-session drawdown and daily high–low range divided by the prior close. Broader feature groups gave mixed results. External additions showed no consistent improvement across ranking and calibration metrics, and their historical release timing remained unverified.
- On the previously explored November 18, 2025 to November 17, 2026 test, Random Forest had PR-AUC of 0.1200, compared with 0.0530 for XGBoost and 0.0203 for historical frequency. The test had five downside-event windows among 246 labeled signals, and the five-session windows overlap.
- The selected partial-exposure rule targets 100% SPY when predicted risk is at or below 5% and 50% otherwise. It rebalances at the next open when the target changes. With zero costs, it returned 9.46% versus 10.41% for buy-and-hold, with annualized volatility of 10.28% versus 13.77% and maximum drawdown of −7.47% versus −9.13%. Its Sharpe ratio was 0.5740 versus 0.5221. At an illustrative fee of 5 basis points per traded side, its return was 7.75% and its Sharpe fell to 0.4209 versus 0.5185 for buy-and-hold.

## Reproduce the analyses

Use Python 3.9.6, the original working interpreter. From this folder, create a virtual environment and install the pinned notebook packages.

```sh
python3.9 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p Data Outputs
```

Select the new environment as the kernel in your Jupyter-capable editor. Use the repository root or `Notebooks/` as the working directory. Run notebooks 01 and 02 independently from a fresh kernel after adding their inputs. Notebook 02 writes `Outputs/SPY_fixed_split_test_predictions_20261130.csv` and reads it back for its original trading experiments.

Notebook 03 looks for `Data/Bloomberg SPY+SPX.xlsx` under the working directory, then one level up if the working directory has no `Data/`. It only needs that workbook and the listed packages. Its original macOS code loads the OpenMP library at `/opt/anaconda3/lib/libomp.dylib` if present. On macOS, ensure XGBoost can load a compatible OpenMP runtime in the selected kernel.

## Local data and coverage

Use the original local snapshots with the names below. The local review folder contains copies of the inputs used by these notebooks. Git ignores `Data/` and `Outputs/`. Keep those files local and confirm redistribution rights for the workbook, provider CSVs, and any notebook outputs derived from them before sharing publicly.

| Files under `Data/` | Used by |
| --- | --- |
| `Bloomberg SPY+SPX.xlsx` | 01, 02, 03. Uses the team-provided SPY OHLC and volume columns. |
| `VIX_History.csv`, `VIX9D_History.csv`, `VVIX_History.csv` | 01 and 02. The VIX calendar also supplies one execution date in 02. |
| `DGS2.csv`, `DGS10.csv`, `T10Y2Y.csv`, `DFF.csv` | 01 and 02. Treasury yields, curve slope and effective fed funds. |
| `DFEDTARU.csv`, `CPIAUCSL.csv`, `INDPRO.csv` | 01. Upper target rate, revised CPI and revised industrial production. |
| `BAMLC0A0CM.csv`, `BAMLH0A0HYM2.csv`, `FRED_BAMLC0A0CM_20261120.csv`, `FRED_BAMLH0A0HYM2_20261120.csv` | 01. Original and refreshed ICE credit-spread snapshots. |

The team did not verify Bloomberg's price adjustment conventions, volume units or original OHLC mapping against provider metadata. The portfolios use price returns and historical opening prices as execution proxies. Local credit records begin in late 2023. Observation dates and fixed lags do not establish point-in-time availability. Monthly CPI and industrial production are shown at observation frequency because historical release times and vintages were unavailable. The annual validation, rule-development and fixed-test periods were previously explored.

## Source mapping

| Original notebook | Consolidated sections |
| --- | --- |
| `20261119 Analysis_V2.ipynb` | **01** contains the workbook audit, SPY EDA, Phase 2 macro-financial screens and policy/CPI/industrial-production audit. **02** contains direction and downside classification, SPY-only feature comparisons, risk-score diagnostics and Phase 3 external feature comparisons. |
| `20261120 External Market EDA.ipynb` | **01** contains source coverage, alignment, distributions, correlations and the lagged downside screen. |
| `20261130 SPY_ML_Trading_Strategy_V2.ipynb` | **02** contains the frozen model comparison, exploratory trading diagnostics, development-period rule selection and rebalancing sensitivity. |
| `20261130 SPY_ML_Final.ipynb` | **03** is the exact original file. SHA-256 `cddd22166ed330a72610fb197dec0e80cdf89485e79edf40059c479aa550861b`. |

The consolidation drops duplicate raw-workbook previews, a redundant date print, environment/path diagnostics and one external-model calibration draft that had no saved results. The executed calibration and lag-sensitivity tables are retained.

## Verification

All three notebooks passed Jupyter format validation. Notebooks 01 and 02 ran independently in the project's Python 3.9.6 environment with the local input snapshots. Their 76 retained tables matched at the displayed precision and their 33 retained charts reproduced byte for byte. The forecast export differed by at most about `5.6e-17` in Random Forest probabilities, consistent with floating-point rounding in the parallel forest. Dates, labels, returns and all four tested threshold classifications matched. The delivered notebooks retain the original saved outputs.

The original four notebooks passed SHA-256 checks after consolidation. Notebook 03 was validated without execution and its SHA-256 matches the source.
