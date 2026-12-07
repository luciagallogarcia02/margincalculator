"""The margin calculator along each simulated month, with the portfolio held unchanged, the cash
buffer that covers the month at 99% confidence, and their charts in EUR millions."""

import pandas as pd
from matplotlib.figure import Figure

from margincalculator.config import POINT_VALUE
from margincalculator.prisma import PrismaModel
from stressed_margin.config import CONFIDENCE
from stressed_margin.paths import future_prices

BLUE = "#257de0"
TODAY = "#6b6b6b"


def margin_path(px: pd.DataFrame, positions: pd.Series, returns, margin_today: float) -> pd.DataFrame:
    """One row per trading day of the month, day 0 being today, in EUR:

    variation_margin: paid (+) or received (-) since today: the futures' price change, settled daily in cash
    initial_margin: as the price history continued by the path gives it
    margin_increase: initial margin - today's
    cash_need: cash needed on top of today's margin = margin_increase + variation margin
    """
    future = future_prices(px, returns)
    dates = [px.index[-1], *future.index]
    model = PrismaModel(pd.concat([px, future]))  # the price history continued by the path
    prices = model.px.loc[dates, positions.index]

    margin = [model.initial_margin(positions, date)["initial_margin"] for date in future.index]
    path = pd.DataFrame({
        "variation_margin": (prices.iloc[0] - prices).dot(positions).to_numpy() * POINT_VALUE,  # a loss is paid
        "initial_margin": [margin_today, *margin],
    },index=pd.RangeIndex(len(dates), name="day"))
    path["margin_increase"] = path["initial_margin"] - margin_today
    path["cash_need"] = path["margin_increase"] + path["variation_margin"]
    return path


def summary(paths: list, margin_today: float) -> pd.Series:
    """One shock's paths in EUR: the 99% quantile of each path's peaks, and the median IM on day 21.
    
    The cash buffer covers the peak cash need: the margin increase plus the variation margin paid so far.
    It is NOT the sum of the two peaks, which can come on different days or paths.
    """
    worst = pd.DataFrame({
        "peak IM increase": [path["margin_increase"].max() for path in paths],
        "peak variation margin": [path["variation_margin"].max() for path in paths],
        "cash buffer": [path["cash_need"].max() for path in paths],
    }).quantile(CONFIDENCE)
    return pd.Series({
        "paths": len(paths),
        "IM in 1 month (median)": pd.Series([path["initial_margin"].iloc[-1] for path in paths]).median(),
        "peak IM increase": worst["peak IM increase"],
        "peak IM increase %": 100 * worst["peak IM increase"] / margin_today,
        "peak variation margin": worst["peak variation margin"],
        "cash buffer": worst["cash buffer"],
    })


def fan_chart(paths: dict, margin_today: float) -> Figure:
    """Initial margin over the month for each shock: the median and the 1% to 99% band of its paths."""
    fig = Figure(figsize=(12, 7), layout="constrained")
    fig.suptitle("Initial margin over one month, EUR m: median and 1% to 99% of paths")
    axes = fig.subplots(-(-len(paths) // 3), 3, sharex=True, sharey=True).flat
    for ax, (name, shock_paths) in zip(axes, paths.items()):
        margin = pd.DataFrame([path["initial_margin"] / 1e6 for path in shock_paths])  # a row per path
        ax.fill_between(margin.columns, margin.quantile(1 - CONFIDENCE), margin.quantile(CONFIDENCE),
                        color=BLUE, alpha=0.25, linewidth=0, label="1% to 99%")
        ax.plot(margin.columns, margin.median(), color=BLUE, linewidth=1.5, label="median")
        ax.axhline(margin_today / 1e6, color=TODAY, linewidth=1, linestyle="--", label="today")
        ax.set_title(f"{name} ({len(shock_paths)} paths)", fontsize="medium")
    fig.axes[0].legend(fontsize="small")
    fig.supxlabel("trading days from today")
    return fig


def buffer_chart(table: pd.DataFrame) -> Figure:
    """The cash buffer of each shock: the cash that covers the month at 99% confidence."""
    buffer = table["cash buffer"].iloc[::-1] / 1e6  # first shock at the top
    fig = Figure(figsize=(9, 6), layout="constrained")
    ax = fig.subplots()
    bars = ax.barh(buffer.index, buffer, color=BLUE, height=0.6)
    ax.bar_label(bars, fmt="{:,.1f}", padding=3, fontsize="small")
    ax.margins(x=0.08)  # room for the labels
    ax.set_title("Cash buffer for one month at 99% confidence, EUR m")
    return fig
