"""Initial margin of a portfolio of bond futures on one date, or on each trading day of a range.
Run this file for inputs/portfolio/portfolio.csv on 2024-08-16. For another portfolio, date or range:
main("inputs/portfolio/portfolio.csv", "2024-03-25", "2024-08-16").
"""
import pandas as pd

from margincalculator.config import PORTFOLIO_FILE, PRICE_FILE, Params
from margincalculator.preprocessing import load_prices, remove_bad_prices
from margincalculator.prisma import PrismaModel


def margin_table(model: PrismaModel, positions: pd.Series, as_of) -> pd.DataFrame:
    """Each instrument on its own, then the whole portfolio: the gap is the diversification benefit."""
    table = pd.DataFrame({c: model.initial_margin(positions[[c]], as_of) for c in positions.index})
    table["sum"] = table.sum(axis=1)
    table["portfolio"] = model.initial_margin(positions, as_of)
    return table


def diversification_benefit(table: pd.DataFrame) -> float:
    return table.at["initial_margin", "sum"] - table.at["initial_margin", "portfolio"]


def main(portfolio=PORTFOLIO_FILE, start="2024-08-16", end=None) -> pd.DataFrame:
    """Initial margin in EUR. One date: each instrument on its own, their sum and the portfolio.
    A range: the portfolio and its diversification benefit on each trading day."""
    p = Params()
    px = remove_bad_prices(load_prices(PRICE_FILE), p)
    positions = pd.read_csv(portfolio, index_col="instrument")["contracts"]
    model = PrismaModel(px, p)  # returns and volatilities computed once, for every date

    if end is None:
        table = margin_table(model, positions, start)
    else:
        rows = {}
        for day in px.loc[start:end].index:  # trading days only
            day_table = margin_table(model, positions, day)
            rows[day] = {**day_table["portfolio"], "diversification_benefit": diversification_benefit(day_table)}
        table = pd.DataFrame(rows).T.rename_axis("date")
    print(table.to_string(float_format="{:,.0f}".format))
    return table


if __name__ == "__main__":
    main()
