"""Data preprocessing: load the price history, remove bad prices, compute returns around rolls."""

import numpy as np
import pandas as pd

from .config import INSTRUMENTS, Params


def load_prices(path) -> pd.DataFrame:
    """Daily settlement prices, oldest first, one column per instrument (OAT, UB, ...)."""
    px = pd.read_csv(path, index_col=0, parse_dates=True).sort_index()
    return px.rename(
        columns={c.ticker: name for name, c in INSTRUMENTS.items()})[list(INSTRUMENTS)]


def remove_bad_prices(px: pd.DataFrame, p: Params) -> pd.DataFrame:
    """Set price outliers to NaN with a centred rolling-median filter.

    gap = log(price / median of the "outlier_window" prices before and after it).
    A price is an outlier if |gap| > "outlier_threshold" x typical daily move, 
    where the typical daily move is the median daily return over a year.
    """
    typical_move = (np.log(px / px.shift()).abs().rolling(250, center=True, min_periods=60).median())
    gap = np.log(px / px.rolling(2 * p.outlier_window + 1, center=True, min_periods=10,).median())
    bad = gap.abs() > p.outlier_threshold * typical_move
    for name in bad.columns[bad.any()]:
        dates = bad.index[bad[name]]
        print(f"data check: removed {len(dates)} {name} prices, "f"{dates[0]:%Y-%m-%d} to {dates[-1]:%Y-%m-%d}")
    return px.mask(bad)


def roll_days(dates: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Return the futures roll dates in "dates": the first date after each last trading day.

    Eurex Euro government bond futures deliver on the 10th of Mar/Jun/Sep/Dec (or the next
    exchange day) and stop trading 2 exchange days before.
    Limitation: Exchange holidays are ignored.
    """
    rolls = []
    for year in range(dates[0].year, dates[-1].year + 1):
        for month in (3, 6, 9, 12):
            delivery_day = pd.Timestamp(year, month, 10) + pd.offsets.BDay(0)
            last_trading_day = delivery_day - pd.offsets.BDay(2)
            after_last_trading_day = dates[dates > last_trading_day]
            if len(after_last_trading_day):
                rolls.append(after_last_trading_day[0])
    return pd.DatetimeIndex(rolls)


def log_returns(px: pd.DataFrame, days: int) -> pd.DataFrame:
    """Log returns over "days" trading days.

    NaN (skipped) if either price is missing, or if the window spans a roll.
    """
    rolled = pd.Series(px.index.isin(roll_days(px.index)), index=px.index)
    spans_roll = rolled.astype(int).rolling(days, min_periods=1).max() > 0
    returns = np.log(px / px.shift(days))
    returns[spans_roll] = np.nan
    return returns
