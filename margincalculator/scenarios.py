"""Filtered historical and stress period scenarios."""

import pandas as pd

from .config import Params, stress_circular
from .preprocessing import log_returns


def returns_and_volatility(px: pd.DataFrame, p: Params):
    """Holding-period log returns and the EWMA volatility of daily returns, over the whole price history.

    Each value uses prices up to its own date, so both are computed once and reused for every as-of date.
    """
    returns = log_returns(px, p.holding_period)
    vol = log_returns(px, 1).pow(2).ewm(alpha=1 - p.ewma_lambda).mean().pow(0.5)
    return returns, vol


def scenario_returns(returns: pd.DataFrame, vol: pd.DataFrame, as_of, p: Params):
    """Log returns over the holding period for the filtered historical and stress period scenarios, for every instrument.

    The holding period is 2 days (liquidation group split PFI01_HP2).
    Filtered historical scenarios are rescaled to today's volatility, floored at its average
    over the last 750 days (the scenario period).
    Stress period scenarios are unfiltered returns on the stress periods of Eurex.
    """
    returns, vol = returns.loc[:as_of], vol.loc[:as_of]
    # Volatility floor: today's volatility, but never below its average over the scenario period.
    current_vol = vol.iloc[-1].clip(lower=vol.iloc[-p.filtered_scenarios:].mean())
    # Filtering: rescale each historical return from the volatility of its day to today's.
    filtered = returns * current_vol / vol.shift(p.holding_period)

    stress_period = pd.concat([returns.loc[start:end] for start, end in stress_circular(as_of).periods])
    return filtered, stress_period.tail(p.stress_scenarios)


def scenarios_for_instruments(scenarios, instruments: list, p: Params):
    """The scenarios of the instruments held, on dates where every one of them has a return:
    the last 750 filtered historical dates, and every stress period date they all traded."""
    filtered, stress_period = (s[instruments].dropna() for s in scenarios)
    return filtered.tail(p.filtered_scenarios), stress_period
