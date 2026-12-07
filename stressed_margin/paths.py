"""One month of daily returns after today, simulated under a shock, and the prices they give."""

import numpy as np
import pandas as pd

from margincalculator.config import Params
from margincalculator.preprocessing import log_returns
from margincalculator.scenarios import returns_and_volatility
from stressed_margin.config import DEGREES_OF_FREEDOM, HORIZON, SEED, Shock


def simulated_returns(px: pd.DataFrame, shock: Shock, paths: int) -> np.ndarray:
    """Simulated daily log returns, shape (paths, days, instruments).
    Today's EWMA volatilities and correlations (the model's decay), multiplied by the shock's.
    Returns are Student-t: one fat-tail draw per day for all instruments, so their big moves come on the same days.
    """
    p = Params()
    volatility = returns_and_volatility(px, p)[1].iloc[-1] * shock.volatility
    today = (log_returns(px, 1).ewm(alpha=1 - p.ewma_lambda).corr().loc[px.index[-1]].to_numpy())
    correlation = today * shock.correlation
    np.fill_diagonal(correlation, 1)  # each instrument with itself
    covariance = correlation * np.outer(volatility, volatility)

    rng = np.random.default_rng(SEED)
    normal = rng.multivariate_normal(np.zeros(len(volatility)), covariance, size=(paths, HORIZON))
    chi_square = rng.chisquare(DEGREES_OF_FREEDOM, size=(paths, HORIZON, 1))
    return normal * np.sqrt((DEGREES_OF_FREEDOM - 2) / chi_square)  # variance unchanged by the fat tails


def future_prices(px: pd.DataFrame, returns) -> pd.DataFrame:
    """Prices on the business days after today: today's prices moved by the returns, day after day."""
    dates = pd.bdate_range(px.index[-1], periods=HORIZON + 1)[1:]
    cumulative = pd.DataFrame(np.cumsum(np.asarray(returns), axis=0), index=dates, columns=px.columns)
    return px.iloc[-1] * np.exp(cumulative)
