"""Stressed initial margin over a one-month horizon, and the cash buffer that covers it at 99% confidence.
Run this file for inputs/portfolio/portfolio.csv. It saves the summary table and charts in stressed_margin/results/.
"""

import pandas as pd

from margincalculator.config import PORTFOLIO_FILE, PRICE_FILE, Params
from margincalculator.preprocessing import load_prices, remove_bad_prices
from margincalculator.prisma import PrismaModel
from stressed_margin.buffer import buffer_chart, fan_chart, margin_path, summary
from stressed_margin.config import AS_OF, PATHS, RESULTS_DIR, SHOCKS
from stressed_margin.paths import simulated_returns


def main(portfolio=PORTFOLIO_FILE) -> pd.DataFrame:
    """One row per hypothetical shock."""
    p = Params()
    px = remove_bad_prices(load_prices(PRICE_FILE), p).loc[:AS_OF]
    positions = pd.read_csv(portfolio, index_col="instrument")["contracts"]
    margin_today = PrismaModel(px, p).initial_margin(positions, AS_OF)["initial_margin"]

    # For each shock: PATHS simulated months of daily returns, and the margin calculator along each month, every day.
    paths = {}
    for name, shock in SHOCKS.items():
        shock_months = simulated_returns(px, shock, PATHS)
        paths[name] = []
        for returns in shock_months:  # one simulated month at a time
            paths[name].append(margin_path(px, positions, returns, margin_today))

    table = pd.DataFrame({name: summary(shock_paths, margin_today) for name, shock_paths in paths.items()}).T
    print(f"Initial margin today ({AS_OF}): {margin_today:,.0f} EUR")
    print(table.to_string(float_format="{:,.0f}".format))
    
    RESULTS_DIR.mkdir(exist_ok=True)
    table.to_csv(RESULTS_DIR / "summary.csv")
    fan_chart(paths, margin_today).savefig(RESULTS_DIR / "margin_fan.png")
    buffer_chart(table).savefig(RESULTS_DIR / "cash_buffer.png")
    return table


if __name__ == "__main__":
    main()
