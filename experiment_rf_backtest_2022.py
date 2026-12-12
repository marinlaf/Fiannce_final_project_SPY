"""Run an annual SPY-or-cash backtest using the preceding year's forecasts."""
import argparse

import pandas as pd

from scripts.tune_random_forest import CSV, OUT
from src.spy_core import read_prices


def run_backtest(year=2022, percentile=90):
    if not 0 < percentile < 100:
        raise ValueError('Percentile must be between 0 and 100.')
    output_dir = OUT / 'walk_forward_rf'
    forecasts = pd.read_csv(
        output_dir / 'daily_forecasts.csv', parse_dates=['signal_date', 'entry_date'],
    )
    prior = forecasts.loc[forecasts.validation_year.eq(year - 1)]
    current = forecasts.loc[forecasts.validation_year.eq(year)].copy()
    if prior.empty or current.empty or prior.signal_date.max() >= current.signal_date.min():
        raise ValueError(f'Expected {year - 1} calibration forecasts before the {year} signals.')
    cutoffs = prior.groupby('model').event_probability.quantile(percentile / 100)
    current['cutoff'] = current.model.map(cutoffs)
    if current.cutoff.isna().any():
        raise ValueError(f'Each evaluated model needs a cutoff from {year - 1}.')
    current['hold_spy'] = current.event_probability.le(current.cutoff)
    positions = current.pivot(index='entry_date', columns='model', values='hold_spy')

    opens = read_prices(CSV)['open']
    next_open_returns = opens.shift(-1).div(opens).sub(1)
    market_returns = next_open_returns.loc[positions.index.min():positions.index.max()]
    if not positions.index.equals(market_returns.index) or positions.isna().any().any():
        raise ValueError('Both models must have a position on every session in the comparison.')
    if market_returns.isna().any():
        raise ValueError('Missing open prices in the comparison period.')

    daily_returns = positions.mul(market_returns, axis=0)
    daily_returns['Buy and hold'] = market_returns
    wealth = (1 + daily_returns).cumprod()
    # Include starting capital in the running peak so first-day losses count.
    drawdown = wealth.div(wealth.cummax().clip(lower=1)).sub(1)
    summary = pd.DataFrame({
        'mean_daily_return': daily_returns.mean(),
        'daily_volatility': daily_returns.std(),
        'annualized_mean_return': daily_returns.mean() * 252,
        'annualized_volatility': daily_returns.std() * 252**0.5,
        'cumulative_return': wealth.iloc[-1] - 1,
        'maximum_drawdown': drawdown.min(),
    })
    return positions, daily_returns, summary, cutoffs


def main(year=2022, percentile=90):
    positions, daily_returns, summary, cutoffs = run_backtest(year, percentile)
    output_dir = OUT / 'walk_forward_rf'
    prefix = str(year) if percentile == 90 else f'{year}_p{percentile}'
    daily = positions.add_suffix(' position').join(daily_returns.add_suffix(' return'))
    daily.to_csv(output_dir / f'{prefix}_backtest_daily.csv')
    summary.to_csv(output_dir / f'{prefix}_backtest_summary.csv')
    print('Downside probability cutoffs')
    print(cutoffs.to_string(float_format=lambda value: f'{value:.2%}'))
    print('Cash sessions')
    print((~positions).sum().to_string())
    print(f'{len(daily_returns)} open-to-open returns beginning {daily_returns.index.min().date()}')
    print(summary.to_string(float_format=lambda value: f'{value:.2%}'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--year', type=int, default=2022)
    parser.add_argument('--percentile', type=int, default=90)
    args = parser.parse_args()
    main(args.year, args.percentile)
