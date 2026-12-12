"""Compare the locked Random Forest and 9/127 SMA over the shared 2026 window."""
import pandas as pd

from scripts.experiment_rf_backtest_2022 import run_backtest
from scripts.tune_random_forest import CSV, OUT
from src.spy_core import read_prices


def main():
    _, rf_returns, _, _ = run_backtest(year=2026, percentile=80)
    prices = read_prices(CSV)
    fast = prices.close.rolling(9).mean()
    slow = prices.close.rolling(127).mean()
    # The signal from the previous close sets the position at today's open.
    sma_position = fast.gt(slow).where(slow.notna()).shift(1).reindex(rf_returns.index)
    if sma_position.isna().any():
        raise ValueError('Missing SMA position on a Random Forest evaluation date.')

    daily = rf_returns[['Original RF', 'Buy and hold']].copy()
    daily.insert(1, 'SMA 9/127', daily['Buy and hold'].where(sma_position.astype(bool), 0))
    wealth = (1 + daily).cumprod()
    summary = pd.DataFrame({
        'mean_daily_return': daily.mean(),
        'daily_volatility': daily.std(),
        'annualized_mean_return': daily.mean() * 252,
        'annualized_volatility': daily.std() * 252**0.5,
        'cumulative_return': wealth.iloc[-1] - 1,
        'maximum_drawdown': (wealth.div(wealth.cummax().clip(lower=1)) - 1).min(),
    })
    end = prices.index[prices.index.get_loc(daily.index[-1]) + 1]
    output = OUT / 'walk_forward_rf'
    daily.to_csv(output / 'rf_sma_2026_daily.csv')
    summary.to_csv(output / 'rf_sma_2026_summary.csv', index_label='strategy')
    print(f'{len(daily)} open-to-open returns, {daily.index[0].date()} to {end.date()}')
    print(summary.to_string(float_format=lambda value: f'{value:.2%}'))


if __name__ == '__main__':
    main()
