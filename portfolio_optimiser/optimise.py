"""The DV01-neutral portfolio with the highest expected return whose initial margin fits the budget,
and what it is measured by: DV01, expected return and margin, in EUR. A portfolio is contracts per future.
"""
import numpy as np
import pandas as pd
from scipy.optimize import NonlinearConstraint, differential_evolution

from portfolio_optimiser.config import Inputs


def net_dv01(contracts: pd.Series, inputs: Inputs) -> float:
    """EUR the portfolio gains if every yield falls 1 bp: 0 when it is DV01 neutral."""
    return float((contracts * inputs.universe["dv01"]).sum())


def gross_dv01(contracts: pd.Series, inputs: Inputs) -> float:
    """EUR per bp of all the positions, longs and shorts added up: the portfolio's size."""
    return float((contracts * inputs.universe["dv01"]).abs().sum())


def expected_return(contracts: pd.Series, inputs: Inputs) -> float:
    """EUR over a year: contracts x DV01 x expected yield fall in bp, added up over the futures."""
    universe = inputs.universe
    return float((contracts * universe["dv01"] * universe["expected_return"]).sum())


def dv01_neutral(free, inputs: Inputs) -> pd.Series:
    """Contracts per future with net DV01 = 0."""
    dv01 = inputs.universe["dv01"].to_numpy()
    last = -np.dot(free, dv01[:-1]) / dv01[-1]
    return pd.Series([*free, last], index=inputs.universe.index)


def best_return_per_margin(model, inputs: Inputs) -> pd.Series:
    """Contracts with the highest expected return such that:

    initial_margin <= margin_budget, net DV01 = 0, |contracts| <= max_contracts
    The margin grows in proportion to size, so this is the best return per EUR of margin, sized to the budget.
    Differential evolution: a global search without gradients, as the margin (a quantile of scenarios) 
    is not smooth in the positions.
    Contracts are rounded to whole numbers at the end.
    """
    limits = inputs.universe["max_contracts"].to_numpy()
    constraints = [
        NonlinearConstraint(lambda free: model.initial_margin(dv01_neutral(free, inputs), inputs.as_of)["initial_margin"],
                            0, inputs.margin_budget),
        NonlinearConstraint(lambda free: abs(dv01_neutral(free, inputs).iloc[-1]), 0, limits[-1]),
    ]
    result = differential_evolution(
        lambda free: -expected_return(dv01_neutral(free, inputs), inputs),
        bounds=[(-m, m) for m in limits[:-1]], constraints=constraints, seed=inputs.seed, polish=False)
    return dv01_neutral(result.x, inputs).round()


def summary(contracts: pd.Series, model, inputs: Inputs) -> pd.Series:
    """A portfolio's numbers: contracts, DV01s, expected return, initial margin and its parts."""
    margin = model.initial_margin(contracts, inputs.as_of)
    ret = expected_return(contracts, inputs)
    return pd.Series(
        {
            **{f"{c} contracts": n for c, n in contracts.items()},
            "net DV01": net_dv01(contracts, inputs),
            "gross DV01": gross_dv01(contracts, inputs),
            "expected return": ret,
            "initial margin": margin["initial_margin"],
            "return / margin": ret / margin["initial_margin"],
            "filtered historical VaR": margin["filtered_historical_var"],
            "correlation break adjustment": margin["correlation_break_adjustment"],
            "stress period VaR": margin["stress_period_var"],
            "liquidity": margin["liquidity_risk_component"],
        }
    )
