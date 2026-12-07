"""The trade-off between expected return and margin: random DV01-neutral portfolios against the
optimal one, and the charts, in EUR millions (DV01 in EUR thousands per bp).
"""
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from portfolio_optimiser.config import Inputs
from portfolio_optimiser.optimise import expected_return, gross_dv01

OPTIMAL = "#257de0"  # blue: the optimal portfolio
CLOUD = "#b4b4b4"  # grey: the random portfolios


def random_portfolios(inputs: Inputs) -> list:
    """DV01-neutral portfolios in random directions: a random DV01 per future, minus their average so they
    net to 0, each the way round that has a positive expected return. Position limits are not applied."""
    universe = inputs.universe
    rng = np.random.default_rng(inputs.seed)
    dv01 = rng.standard_normal((inputs.random_portfolios, len(universe)))
    dv01 -= dv01.mean(axis=1, keepdims=True)  # net DV01 = 0
    portfolios = [pd.Series(row, index=universe.index) / universe["dv01"] for row in dv01]
    return [c if expected_return(c, inputs) >= 0 else -c for c in portfolios]


def tradeoff(portfolios, model, inputs: Inputs, size: float) -> pd.DataFrame:
    """Each portfolio scaled to the same gross DV01 (size, EUR per bp): its initial margin and expected return
    in EUR, one row per portfolio."""
    rows = []
    for contracts in portfolios:
        contracts = contracts * size / gross_dv01(contracts, inputs)
        rows.append({"initial_margin": model.initial_margin(contracts, inputs.as_of)["initial_margin"],
                    "expected_return": expected_return(contracts, inputs)})
    return pd.DataFrame(rows)


def tradeoff_chart(cloud: pd.DataFrame, optimal: pd.Series) -> Figure:
    """Expected return against initial margin of the random portfolios (grey) and the optimal one (blue),
    all with the optimal one's gross DV01. The line from 0 through the optimal one has its return / margin
    as slope: a portfolio above it would earn more per EUR of margin."""
    margin, ret = optimal["initial margin"] / 1e6, optimal["expected return"] / 1e6
    fig = Figure(figsize=(8, 6), layout="constrained")
    ax = fig.subplots()
    ax.scatter(cloud["initial_margin"] / 1e6, cloud["expected_return"] / 1e6, s=8, color=CLOUD, alpha=0.5,
               label="random portfolios")
    ax.axline((0, 0), (margin, ret), color=OPTIMAL, linewidth=1, label=f"return / margin: {ret / margin:.2f} of return per EUR of margin")
    ax.scatter(margin, ret, s=90, color=OPTIMAL, edgecolor="white", zorder=3, label="optimal portfolio")
    ax.set(xlabel="initial margin today, EUR m", ylabel="expected return over a year, EUR m",
        xlim=(0, None), ylim=(0, None),
        title=f"DV01-neutral portfolios, all with {optimal['gross DV01'] / 1e3:.0f} EUR per bp of gross DV01")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left")
    return fig


def positions_chart(contracts: pd.Series, inputs: Inputs) -> Figure:
    """DV01 per future of the optimal portfolio, labelled with its contracts: longs right, shorts left."""
    dv01 = contracts * inputs.universe["dv01"] / 1e3
    fig = Figure(figsize=(9, 5), layout="constrained")
    ax = fig.subplots()
    bars = ax.barh(dv01.index, dv01, color=OPTIMAL)
    ax.bar_label(bars, labels=[f"{n:+,.0f}" for n in contracts], padding=3)
    ax.axvline(0, color="grey")
    ax.invert_yaxis()  # first future at the top
    ax.margins(x=0.15)  # room for the labels
    ax.set(xlabel="DV01, EUR thousands per bp (labels: contracts)",
           title="Positions of the optimal portfolio: they net to 0 DV01")
    return fig
