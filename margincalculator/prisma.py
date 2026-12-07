"""Eurex Prisma initial margin for one liquidation group split, following the 2014 brochure.

Initial margin = market risk component + liquidity risk component
Market risk component = max(filtered historical VaR + correlation break adjustment, stress period VaR)

Steps, in the 2014 brochure's terms:
1. Scenario prices: 750 filtered historical and stress period scenarios, per instrument.
2. Profit and loss: scenario price versus current neutral price, per instrument.
3. Subsamples: n = holding period subsamples, so time periods don't overlap.
4. Aggregation: instruments' profit and loss added up for each scenario.
5. Value-at-risk: per subsample, then the mean, for filtered historical and stress separately.
6. Market risk: filtered historical (+ correlation break adjustment) floored by stress.
7. Initial margin: market risk component + liquidity risk component.
"""

import functools

import numpy as np
import pandas as pd

from .config import INSTRUMENTS, POINT_VALUE, Params, stress_circular
from .scenarios import returns_and_volatility, scenario_returns, scenarios_for_instruments


def scenario_prices(returns, neutral_prices) -> pd.DataFrame:
    """Scenario price of each instrument: its current neutral price moved by the scenario's log return."""
    return neutral_prices * np.exp(returns)


def profit_and_loss(scenario_price, neutral_prices, positions) -> np.ndarray:
    """P&L in EUR per scenario and instrument: (scenario price - current neutral price) * position."""
    return ((scenario_price - neutral_prices) * positions * POINT_VALUE).to_numpy()


def aggregate_per_scenario(pnl):
    """P&L of the liquidation group per scenario: the instruments (the last axis) added up."""
    return pnl.sum(axis=-1)


def value_at_risk(pnl, confidence):
    """Loss not exceeded with the given confidence."""
    return -np.quantile(pnl, 1 - confidence, axis=0)


def subsamples(pnl, n):
    """Interleave scenarios into n subsamples, so the n-day returns in each one don't overlap."""
    return [pnl[k::n] for k in range(n)]


def correlation_break_adjustment(pnl, var, p: Params):
    """Extra margin in EUR in case the portfolio's offsets break down. Our own model, not Prisma's.

    The discount is how much cheaper it is to margin the instruments together rather than separately.
    1. Full: the discount over all scenarios.
    2. Worst: the smallest discount in any stretch of 80 consecutive scenarios (about eight months).
    3. Adjustment = sum of instrument VaRs x (full - worst), between 0 and the whole discount.
    It is 0 for a single instrument or for positions that move the same way: there is no discount to lose.
    """
    if pnl.shape[1] == 1:
        return 0.0

    def diversification(pnl):
        """The discount: 1 - portfolio VaR / sum of each instrument's VaR.
        """
        sum_of_instrument_var = value_at_risk(pnl, p.cba_confidence).clip(min=0).sum(axis=-1)
        portfolio_var = value_at_risk(aggregate_per_scenario(pnl), p.cba_confidence)
        return np.where(sum_of_instrument_var > 0, 1 - portfolio_var / sum_of_instrument_var, 0.0)

    full = diversification(pnl)
    stretches = np.lib.stride_tricks.sliding_window_view(pnl, p.cba_window, axis=0)
    worst = diversification(np.moveaxis(stretches, -1, 0)).min()
    discount_lost = full - worst

    sum_of_instrument_var = value_at_risk(pnl, p.confidence).clip(min=0).sum()
    whole_discount = max(sum_of_instrument_var - var, 0)
    adjustment = sum_of_instrument_var * discount_lost     #In EUR
    return float(np.clip(adjustment, 0, whole_discount))


def liquidity_risk_component(positions, filtered_historical, neutral_prices, p: Params):
    """Extra margin in EUR for the cost of liquidating the positions. A simplified version of Prisma's.

    Returns the sum over instruments of: contracts x (liquidity premium + liquidity factor x one contract's VaR)
    - Liquidity premium: half a tick, as trades happen at bid or ask prices, not at mid.
    - Liquidity factor: the position's share of market capacity, at most 1.
    - One contract's VaR: filtered historical, 99%, so the charge grows with volatility.
    """
    unit_pnl = profit_and_loss(scenario_prices(filtered_historical, neutral_prices), neutral_prices, np.sign(positions))
    unit_var = np.mean([value_at_risk(s, p.confidence) for s in subsamples(unit_pnl, p.holding_period)], axis=0)
    tick = np.array([INSTRUMENTS[c].tick for c in positions.index])
    capacity = np.array([INSTRUMENTS[c].market_capacity for c in positions.index])
    liquidity_premium = 0.5 * tick * POINT_VALUE
    liquidity_factor = np.minimum(positions.abs() / capacity, 1)
    return float((positions.abs() * (liquidity_premium + liquidity_factor * unit_var)).sum())


class PrismaModel:
    """Initial margin on any as-of date of a price history.

    Returns and volatilities only use prices up to their own date, so they are computed once here
    and reused for every as-of date. Each date then only builds its own scenarios and margin.
    """

    def __init__(self, px: pd.DataFrame, p: Params = Params()):
        self.px, self.p = px, p
        self.returns, self.vol = returns_and_volatility(px, p)

    @functools.lru_cache(maxsize=1)
    def scenarios(self, as_of):
        """Filtered historical and stress period scenarios on as_of, for every instrument."""
        return scenario_returns(self.returns, self.vol, as_of, self.p)

    def initial_margin(self, positions: pd.Series, as_of) -> pd.Series:
        """Initial margin in EUR for positions in contracts, e.g. pd.Series({'UB': 10, 'OE': -25})."""
        p = self.p
        positions = positions[positions != 0]
        # Dates where every instrument held has a return: the same dates for all of them.
        filtered_historical, stress_period = scenarios_for_instruments(self.scenarios(as_of), list(positions.index), p)
        neutral_prices = self.px.loc[as_of, positions.index]

        filtered_hist_pnl = profit_and_loss(scenario_prices(filtered_historical, neutral_prices), neutral_prices, positions)
        stress_pnl = profit_and_loss(scenario_prices(stress_period, neutral_prices), neutral_prices, positions)

        filtered_hist, stress = (subsamples(filtered_hist_pnl, p.holding_period), subsamples(stress_pnl, p.holding_period))
        filtered_hist_var = [value_at_risk(aggregate_per_scenario(s), p.confidence) for s in filtered_hist]
        cba = [correlation_break_adjustment(s, var, p) for s, var in zip(filtered_hist, filtered_hist_var)]
        stress_var = [value_at_risk(aggregate_per_scenario(s), stress_circular(as_of).confidence) for s in stress]

        market_risk = max(np.mean(filtered_hist_var) + np.mean(cba), np.mean(stress_var))
        liquidity_risk = liquidity_risk_component(positions, filtered_historical, neutral_prices, p)

        return pd.Series(
            {
                "filtered_historical_var": np.mean(filtered_hist_var),
                "correlation_break_adjustment": np.mean(cba),
                "stress_period_var": np.mean(stress_var),
                "market_risk_component": market_risk,
                "liquidity_risk_component": liquidity_risk,
                "initial_margin": market_risk + liquidity_risk,
            }
        )


def initial_margin(positions: pd.Series, px: pd.DataFrame, as_of, p: Params = Params()) -> pd.Series:
    """Initial margin on one date. For many dates, build one PrismaModel and reuse it."""
    return PrismaModel(px, p).initial_margin(positions, as_of)
