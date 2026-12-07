"""Margin-aware portfolio optimiser: the DV01-neutral portfolio of futures with the highest expected return
per EUR of initial margin, for the inputs in config.py. Run this file. It saves the summary table and charts in portfolio_optimiser/results/.
"""
import pandas as pd

from margincalculator.config import PRICE_FILE, Params
from margincalculator.preprocessing import load_prices, remove_bad_prices
from margincalculator.prisma import PrismaModel
from portfolio_optimiser.config import RESULTS_DIR, Inputs
from portfolio_optimiser.optimise import best_return_per_margin, summary
from portfolio_optimiser.tradeoff_analysis import (
    positions_chart,
    random_portfolios,
    tradeoff,
    tradeoff_chart,
)


def main(inputs: Inputs = Inputs()) -> pd.Series:
    """The optimal portfolio's summary."""
    p = Params()
    px = remove_bad_prices(load_prices(PRICE_FILE), p).loc[: inputs.as_of]
    model = PrismaModel(px, p)

    best = best_return_per_margin(model, inputs)
    table = summary(best, model, inputs).rename("optimal_portfolio")
    print(table.to_string(float_format="{:,.2f}".format))

    # The trade-off: random DV01-neutral portfolios with the same gross DV01 as the optimal one.
    cloud = tradeoff(random_portfolios(inputs), model, inputs, table["gross DV01"])
    
    RESULTS_DIR.mkdir(exist_ok=True)
    table.to_csv(RESULTS_DIR / "summary.csv")
    tradeoff_chart(cloud, table).savefig(RESULTS_DIR / "tradeoff.png")
    positions_chart(best, inputs).savefig(RESULTS_DIR / "positions.png")
    return table


if __name__ == "__main__":
    main()
