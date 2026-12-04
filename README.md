# SPY Machine-Learning Trading Strategy

Team 2 — Finance and Structuring for Data Science  
Assigned asset: **SPY (SPDR S&P 500 ETF Trust)**

## Project overview

This project develops, back-tests, and evaluates trading strategies for SPY using historical market data. It combines a buy-and-hold benchmark and a simple moving-average strategy with machine-learning models that estimate the probability of a short-horizon downside event. The resulting forecasts are converted into trading positions and evaluated using a common back-testing framework.

The project follows the course objective of comparing strategies on both return and risk, including expected and annualized returns, volatility, cumulative performance, and maximum drawdown. The notebook also includes diagnostics and robustness tests for trading rules.

## Strategies covered

- **Buy and hold:** remain fully invested in SPY throughout the test period.
- **Moving-average crossover:** a 9-session versus 127-session simple moving-average strategy.
- **Random Forest:** estimates the probability of a downside event over the next five SPY trading sessions.
- **XGBoost:** provides a second machine-learning model for comparison.
- **Risk-threshold strategies:** the Random Forest and XGBoost forecasts are converted into SPY-or-cash positions using fixed probability thresholds (5%, 10%, 15%, and 20%).
- **Improved Random Forest rules:** additional tests explore hysteresis, persistence, and partial SPY exposure.
- **Partial-exposure robustness:** compares daily rebalancing with rebalancing only when the target allocation changes, including an illustrative transaction-cost sensitivity.

## Data

Place the source files in a folder named `Data/` at the project root:

```text
Data/
├── Bloomberg SPY+SPX.xlsx
└── VIX_History.csv
```

The Bloomberg workbook is expected to contain the date and SPY price/volume fields used by the notebook. The notebook maps the Bloomberg columns to `close`, `open`, `high`, `low`, and `volume`. VIX history is used to supplement the date calendar for signals near the end of the SPY price history.

**Data note:** the notebook flags that Bloomberg dividend and split adjustments have not been independently verified. Results should therefore not automatically be interpreted as verified total returns or executable adjusted-price returns.

## Repository layout

A suggested project structure is:

```text
project-root/
├── Data/
│   ├── Bloomberg SPY+SPX.xlsx
│   └── VIX_History.csv
├── Notebooks/
│   └── 20261130 SPY_ML_Trading_Strategy_V2.ipynb
├── outputs/
│   └── SPY_fixed_split_test_predictions_20261130.csv
├── README.md
└── .gitignore
```

The notebook locates `Data/` relative to the project folder (or its parent when run from `Notebooks/`). It creates the `outputs/` directory and writes the frozen-model test predictions there. Keep the source data files in the expected location.

## Methodology

### Prediction target and features

The machine-learning task is to estimate whether SPY will experience a loss greater than 3% over the next five observed trading sessions. The forward return is measured from the next observed session's open to the close five sessions after the signal date. The event label is therefore based on future prices, while model features are constructed from information available through the signal-date close.

The feature set includes backward-looking SPY returns and lags, moving-average distance, realized volatility, absolute returns, rolling drawdown, intraday range, and relative volume. The notebook includes integrity checks intended to verify that feature calculations use only information available at the signal date.

### Model development and evaluation

The fixed-split model-development stage uses historical observations beginning November 18, 2016. The training period ends before the test period, which begins November 18, 2025. Random Forest and XGBoost models are fitted on the training sample and kept frozen when generating test-period forecasts. The notebook reports classification metrics and probability-calibration diagnostics; final signals without an observed forward outcome are not treated as labeled observations.

### Back-testing conventions

- Signals use information available through the previous close and execute at the next observed SPY open.
- The main test portfolio starts with **$1,000,000** immediately before the November 18, 2025 open and is valued through the November 17, 2026 close.
- Strategies are compared over common dates.
- The main binary strategies hold either 100% SPY or cash; they do not use leverage or short positions.
- Cash earns an effective annualized rate of **3.7%**, applied over 252 trading sessions and split between overnight and intraday intervals.
- The initial purchase counts as a trade. The main Stage 4 comparison assumes no transaction costs and no terminal liquidation.
- The notebook calculates cumulative return, annualized expected return, annualized volatility, Sharpe ratio, maximum drawdown, and time invested, and compares the strategies with buy and hold.

### Further diagnostics and robustness tests

Later notebook stages examine missed gains and avoided losses, forecast-risk bands, holding periods, reversals, and the behavior of alternative decision rules. The improved rules are selected using a separate development period, then evaluated on the fixed final-test period. A final robustness analysis compares partial-exposure rebalancing schedules and an illustrative cost of 5 basis points per traded side.

## Installation

Use Python 3.10–3.13 in a virtual environment. The notebook metadata currently identifies a Python 3.14.7 kernel, but the project dependencies—especially XGBoost and its platform-specific runtime—may not all support every Python version. If installation fails on Python 3.14, create an environment with a supported Python version.

```bash
python -m venv .venv
```

Activate it:

**macOS / Linux**
```bash
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

Install the packages used by the notebook:

```bash
python -m pip install --upgrade pip
python -m pip install jupyter ipykernel numpy pandas openpyxl matplotlib scikit-learn xgboost
```

Launch Jupyter:

```bash
jupyter notebook
```

Select the environment's kernel and open the project notebook.

## Running the notebook

1. Put both source data files in `Data/`.
2. Open the notebook from the project root or from the `Notebooks/` folder.
3. Run the cells from top to bottom. Later stages depend on objects and outputs created in earlier stages.
4. Confirm that the data-integrity assertions pass and that the prediction CSV is created in `outputs/`.
5. Review the printed metrics, tables, and plots for the model and back-test comparisons.

The notebook expects the input filenames and Bloomberg column names described above. If your source files differ, update the data-loading and column-mapping cells before running the analysis.

## Important limitations

- The final test period has already been explored during project development; it is a retrospective evaluation, not a fresh prospective experiment.
- Five-session outcome windows overlap, so event observations and risk-band summaries are not independent.
- The number of observed downside events is limited, making predictive and trading conclusions fragile.
- The improved trading-rule selection is based on a development period; this does not eliminate the retrospective nature of the overall study.
- The main back-test assumes zero transaction costs. The later 5-basis-point analysis is illustrative and should not be treated as a verified estimate of actual execution costs.
- Dividend and split adjustments in the Bloomberg data have not been independently verified.
- Historical back-test performance does not establish that a strategy will perform similarly in the future.

## Course deliverables

The course project calls for a final report describing the trading problem, strategies, data, back-testing procedure, results, and limitations, together with the historical data and documented, reproducible Python code. The team is also expected to send a brief weekly progress report to the instructor by Sunday.

---

**Disclaimer:** This repository is an academic project for educational analysis. It is not investment advice or a recommendation to trade SPY.
