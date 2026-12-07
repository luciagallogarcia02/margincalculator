"""Compare the margin of one long and one short contract with Eurex's published figures.

Run this file to compare every date in Eurex's file and save the comparison and charts to results/.
For one date or a range, printed only: main("2024-08-16") or main("2024-03-25", "2024-08-16").
"""

import pandas as pd
from matplotlib.figure import Figure

from margincalculator.config import EUREX_FILE, INSTRUMENTS, PRICE_FILE, RESULTS_DIR, Params
from margincalculator.preprocessing import load_prices, remove_bad_prices
from margincalculator.prisma import PrismaModel

EUREX, OURS, OURS_STRESS = "#257de0", "#f47230", "#9b1c1c"


def eurex_margins(path) -> dict:
    """Eurex initial margin for one long and one short contract: a table per instrument, one row per date."""
    sheets = pd.read_excel(path, sheet_name=list(INSTRUMENTS), index_col="Date")
    return {instrument: sheet.rename(columns={"Long IM (EUR)": "long", "Short IM (EUR)": "short"})
            for instrument, sheet in sheets.items()}


def compare(model: PrismaModel, eurex: dict, day) -> pd.DataFrame:
    """Our margin and Eurex's for one long and one short contract of each instrument on one date."""
    rows = []
    for instrument in INSTRUMENTS:
        for side, contracts in (("long", 1), ("short", -1)):
            margin = model.initial_margin(pd.Series({instrument: contracts}), day)
            rows.append({"date": day, "instrument": instrument, "side": side, **margin,
                        "eurex": eurex[instrument][side].get(day, float("nan"))})
    return pd.DataFrame(rows).set_index(["date", "instrument", "side"])


def metrics(out: pd.DataFrame) -> pd.DataFrame:
    """Difference % (ours / Eurex - 1) per position, i.e. instrument and side, on the dates Eurex has,
    and over all positions in the last row."""
    difference = out["difference %"].dropna()
    all_positions = pd.concat({("all", ""): difference}, names=["instrument", "side"])
    by_position = pd.concat([difference.droplevel("date"), all_positions.droplevel(-1)])
    grouped = by_position.groupby(level=["instrument", "side"], sort=False)
    return pd.DataFrame(
        {
            "days": grouped.count(),
            "mean difference %": grouped.mean(),
            "mean absolute difference %": grouped.apply(lambda d: d.abs().mean()),
            "max absolute difference %": grouped.apply(lambda d: d.abs().max()),
        }
    )


def chart(out: pd.DataFrame, side: str) -> Figure:
    """Eurex's initial margin and ours over time for one long or one short contract, a panel per instrument.
    Our line turns dark red on the days the stress period VaR sets our margin."""
    margins = out.xs(side, level="side").dropna(subset=["eurex"])
    fig = Figure(figsize=(10, 12), layout="constrained")
    fig.suptitle(f"Initial margin for one {side} contract, EUR")
    for ax, instrument in zip(fig.subplots(len(INSTRUMENTS), sharex=True), INSTRUMENTS):
        m = margins.xs(instrument, level="instrument")
        ax.plot(m.index, m["eurex"], color=EUREX, linewidth=1, label="Eurex")
        ax.plot(m.index, m["initial_margin"], color=OURS, linewidth=1, label="margincalculator")
        # The same line, kept only on stress days; the marker shows a stress day on its own.
        ax.plot(m.index, m["initial_margin"].where(m["from_stress"]), color=OURS_STRESS, linewidth=1,
                marker="o", markersize=1, markeredgewidth=0, label="margincalculator, set by the stress period VaR")
        ax.set_title(instrument)
    fig.axes[0].legend(fontsize="small")
    return fig


def main(start=None, end=None):
    """Compare every date in Eurex's file, or start alone, or start to end, and print the metrics.
    A run over every date also saves the comparison (validation.csv) and the charts to results/.
    """
    p = Params()
    model = PrismaModel(remove_bad_prices(load_prices(PRICE_FILE), p), p)
    eurex = eurex_margins(EUREX_FILE)
    days = pd.concat(eurex.values()).index.unique().sort_values()  # every date in Eurex's file
    if start:
        days = days[(days >= start) & (days <= (end or start))]
    out = pd.concat([compare(model, eurex, day) for day in days])
    out["difference %"] = 100 * (out["initial_margin"] / out["eurex"] - 1)
    out["from_stress"] = out["stress_period_var"] > (out["filtered_historical_var"] + out["correlation_break_adjustment"])
    print(metrics(out).round(1).to_string())

    if start is None:
        out.to_csv(RESULTS_DIR / "validation.csv")
        for side in ("long", "short"):
            chart(out, side).savefig(RESULTS_DIR / f"validation_{side}.png")


if __name__ == "__main__":
    main()
