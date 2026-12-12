# SPY strategy comparison

## What to present

On the same 217 trading intervals, the Random Forest earned slightly more than the moving-average strategy. The moving-average strategy had the lowest volatility and smallest drawdown. SPY buy-and-hold earned the most and had the largest drawdown.

| Strategy | Mean daily return | Daily volatility | Annualized mean return | Annualized volatility | Cumulative return | Maximum drawdown |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest | 0.0202% | 0.7479% | 5.09% | 11.87% | 3.85% | −6.41% |
| 9/127 SMA | 0.0179% | 0.7120% | 4.50% | 11.30% | 3.38% | −5.64% |
| SPY buy-and-hold | 0.0471% | 0.8165% | 11.86% | 12.96% | 9.96% | −8.34% |

![Growth of $100 across the three strategies on shared dates](Outputs/walk_forward_rf/rf_sma_2026_growth.png)

## What we compared

- **Random Forest.** The original six-feature model uses 100 trees, a maximum depth of 5, and a minimum leaf size of 20. It estimates the probability of a loss greater than 3% from the next open to the fifth session’s close. It moves to cash at the next open if the probability exceeds the 80th percentile of its preceding year’s forecasts. The threshold was selected on 2022–2024 development data. The tuned forest showed no consistent trading advantage.
- **Moving average.** The final notebook implements a long-only 9-day / 127-day SMA rule. A fast SMA above the slow SMA signals SPY, and otherwise the strategy holds cash. For this comparison, the prior close’s signal is executed at the next open. Confirm 9/127 as the group’s report version because the exploratory notes also list 8/200 SMA and 8/144 EMA.
- **Shared backtest.** Same Bloomberg prices, from the January 2 to November 12, 2026 opens. All portfolios start at the same value. Returns are open-to-open, with zero trading costs and zero cash interest. Mean return and volatility are annualized using 252 sessions. The figures are pre-tax. Treat this as a retrospective comparison because the MA team had seen test-period results before choosing 9/127.

## Decisions for the meeting

1. **Confirm the two strategies and shared window.** Use the original RF at the 80th-percentile cutoff and the 9/127 SMA if the group confirms that notebook as final.
2. **Agree on the tax scenario.** Specify the classroom rate, the treatment of realized losses, and whether all portfolios are liquidated on the final date. Apply the same assumptions to both strategies and the benchmark. Keep the pre-tax results as a reference.
3. **Divide the report.** The RF subgroup writes the forecast and cutoff methods. The MA subgroup writes the crossover and parameter selection methods. Assign one person to combine the shared backtest results and another to assemble the final report, source code, and data.

## Files to bring

- [Shared summary CSV](Outputs/walk_forward_rf/rf_sma_2026_summary.csv) and [aligned daily returns](Outputs/walk_forward_rf/rf_sma_2026_daily.csv)
- [Comparison script](scripts/compare_rf_sma.py) and [Random Forest cutoff sweep](Outputs/walk_forward_rf/cutoff_sweep_2022_2024.csv)
- [Bloomberg SPY data](Data/Bloomberg%20SPY%2BSPX.xlsx%20-%20Sheet1.csv) and the MA team’s `MA Final SMA_strategy.ipynb`

Run `.venv/bin/python -m scripts.compare_rf_sma` from the project root to regenerate the comparison CSVs.
