"""Settings of the one-month stressed margin analysis: horizon, confidence and hypothetical shocks."""

from dataclasses import dataclass
from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parent / "results"
AS_OF = "2024-08-16"  # today: the last date of the price history
HORIZON = 21  # trading days the portfolio is held: one month
CONFIDENCE = 0.99  # of the cash buffer


@dataclass(frozen=True)
class Shock:
    """A hypothetical market shock."""

    volatility: float = 1.0  # multiplies today's volatility of every instrument for the month, relative to today's
    correlation: float = 1.0  # multiplies today's correlation of every pair: 1 keeps them, 0 drops them


# The hypothetical shocks, each with PATHS simulated months.
SHOCKS = {
    "today's market": Shock(),
    "volatility x2": Shock(volatility=2),
    "volatility x3": Shock(volatility=3),
    "correlations halved": Shock(correlation=0.5),
    "correlations to 0": Shock(correlation=0),
    "simulated crisis": Shock(volatility=3, correlation=0),
}
PATHS = 400  # number of simulated months for each shock
DEGREES_OF_FREEDOM = 4  # Student-t degrees of freedom: a 4-sd day is 1 in 210, against 1 in 15,000 if normal
SEED = 0  # the same random draws for every shock, so they differ only by the shock
