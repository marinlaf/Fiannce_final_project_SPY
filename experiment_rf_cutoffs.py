"""Compare three prior-year forecast percentile rules on 2022–2024 development data."""
import pandas as pd

from scripts.experiment_rf_backtest_2022 import run_backtest
from scripts.tune_random_forest import OUT


def main():
    results = []
    for percentile in (80, 90, 95):
        for year in range(2022, 2025):
            positions, daily_returns, summary, cutoffs = run_backtest(year, percentile)
            results.append(summary.assign(
                year=year,
                percentile=percentile,
                probability_cutoff=cutoffs,
                sessions=len(daily_returns),
                cash_sessions=(~positions).sum().reindex(summary.index, fill_value=0),
            ).rename_axis('model').reset_index())

    annual = pd.concat(results, ignore_index=True)
    annual = annual.loc[annual.model.ne('Buy and hold') | annual.percentile.eq(90)].copy()
    annual['percentile'] = annual.percentile.where(annual.model.ne('Buy and hold')).astype('Int64')
    annual.to_csv(OUT / 'walk_forward_rf' / 'cutoff_sweep_2022_2024.csv', index=False)
    print(annual[['model', 'year', 'percentile', 'cash_sessions',
                  'cumulative_return', 'maximum_drawdown']].to_string(index=False))


if __name__ == '__main__':
    main()
