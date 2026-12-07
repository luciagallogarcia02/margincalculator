"""Instrument specifications and Prisma parameters.

Parameters marked (assumed) are not published by Eurex and are starting points to calibrate.
"""

from dataclasses import dataclass
from pathlib import Path
import pandas as pd

INPUTS_DIR = Path(__file__).resolve().parents[1] / "inputs"
PRICE_FILE = INPUTS_DIR / "data" / "bond_futures_settle_price_20y_2024.csv"
EUREX_FILE = INPUTS_DIR / "data" / "Eurex_IM_Hist_OAT_UB_DU_OE_BTS_20240816.xlsx"
PORTFOLIO_FILE = INPUTS_DIR / "portfolio" / "portfolio.csv"  # columns instrument,contracts
RESULTS_DIR = Path(__file__).resolve().parent / "results"  # validation charts and comparison

POINT_VALUE = 1_000  # EUR per price point: EUR 100,000 nominal, price quoted in % of par


@dataclass(frozen=True)
class Instrument:
    ticker: str
    name: str
    tick: float  # minimum price change, in price points
    market_capacity: int  # contracts the market can absorb (assumed: rough daily volume)


INSTRUMENTS = {
    "OAT": Instrument("OAT1 COMDTY", "Euro-OAT", 0.01, 200_000),
    "UB": Instrument("UB1 COMDTY", "Euro-Buxl", 0.02, 60_000),
    "DU": Instrument("DU1 COMDTY", "Euro-Schatz", 0.005, 400_000),
    "OE": Instrument("OE1 COMDTY", "Euro-Bobl", 0.01, 600_000),
    "BTS": Instrument("BTS1 COMDTY", "Short-Term Euro-BTP", 0.01, 60_000),
}


@dataclass(frozen=True)
class StressCircular:
    """Stress period settings of PFI01 (fixed income futures, 2-day holding period) in one Eurex Clearing circular."""

    number: str
    confidence: float  # stress period VaR quantile
    periods: tuple[tuple[str, str], ...]  # stress period windows


# Stress period settings by effective date.
# Eurex sets the quantile every year so the stress floor matches a 99% VaR measured over 10 years.
# Eurex circular references: https://www.eurex.com/ec-en/find/circulars/
STRESS_CIRCULARS = {
    "2017-10-09": StressCircular(
        "091/17", 0.9605,
        (
            ("2006-02-24", "2006-03-07"), ("2006-11-30", "2006-12-27"),
            ("2007-02-19", "2007-03-14"), ("2008-10-06", "2008-11-06"),
            ("2008-12-10", "2008-12-31"), ("2009-01-05", "2009-01-16"),
            ("2009-03-17", "2009-04-23"), ("2011-08-08", "2011-08-25"),
            ("2011-09-02", "2012-01-04"), ("2013-01-17", "2013-01-22"),
            ("2014-08-29", "2014-09-15"), ("2015-09-29", "2015-10-16"),
        ),
    ),
    "2020-06-29": StressCircular(
        "049/20", 0.9552,
        (
            ("2008-10-03", "2008-11-03"), ("2008-12-09", "2009-01-02"),
            ("2009-03-16", "2009-04-16"), ("2011-08-11", "2011-08-30"),
            ("2011-09-01", "2012-01-13"), ("2012-02-16", "2012-03-06"),
            ("2013-01-18", "2013-01-25"), ("2014-08-28", "2014-10-08"),
            ("2015-10-12", "2015-10-15"), ("2015-12-04", "2015-12-09"),
            ("2015-12-29", "2016-01-18"), ("2020-03-19", "2020-03-30"),
        ),
    ),
    "2021-11-29": StressCircular(
        "094/21", 0.9509,
        (
            ("2008-10-03", "2008-11-03"), ("2008-12-09", "2009-01-02"),
            ("2009-03-16", "2009-04-20"), ("2011-08-11", "2011-08-30"),
            ("2011-09-01", "2012-01-11"), ("2012-02-21", "2012-03-15"),
            ("2014-08-18", "2014-10-08"), ("2017-04-13", "2017-05-05"),
            ("2020-03-20", "2020-04-02"),
        ),
    ),
    "2022-06-20": StressCircular(
        "038/22", 0.9508,
        (
            ("2008-10-03", "2008-10-24"), ("2008-12-09", "2009-01-02"),
            ("2009-03-16", "2009-04-16"), ("2011-08-10", "2012-01-05"),
            ("2012-02-21", "2012-03-13"), ("2014-08-18", "2014-10-08"),
            ("2017-04-13", "2017-05-05"), ("2020-03-20", "2020-04-02"),
            ("2022-04-12", "2022-04-29"),
        ),
    ),
    "2023-04-17": StressCircular(
        "013/23", 0.9382,
        (
            ("2008-12-17", "2009-01-02"), ("2011-09-07", "2011-09-12"),
            ("2011-10-27", "2011-11-11"), ("2011-12-06", "2011-12-30"),
            ("2012-02-22", "2012-03-06"), ("2014-08-18", "2014-10-08"),
            ("2017-04-18", "2017-05-08"), ("2020-03-20", "2020-03-31"),
            ("2022-06-15", "2022-09-08"), ("2022-09-30", "2022-12-27"),
            ("2023-01-26", "2023-02-10"),
        ),
    ),
    "2024-03-25": StressCircular(
        "016/24", 0.9501,
        (
            ("2008-09-16", "2008-10-13"), ("2008-12-17", "2008-12-31"),
            ("2011-08-04", "2011-08-19"), ("2011-09-07", "2011-09-09"),
            ("2011-11-08", "2011-11-25"), ("2011-12-02", "2012-01-04"),
            ("2012-02-16", "2012-03-06"), ("2014-08-26", "2014-10-09"),
            ("2022-06-27", "2022-07-27"), ("2022-09-30", "2022-10-19"),
            ("2022-10-21", "2023-01-06"), ("2023-01-27", "2023-02-16"),
            ("2023-03-15", "2023-04-04"),
        ),
    ),
}


def stress_circular(as_of) -> StressCircular:
    """The circular in force on as_of: the latest one effective by then (091/17 for earlier dates)."""
    in_force = [date for date in STRESS_CIRCULARS if pd.Timestamp(date) <= pd.Timestamp(as_of)]
    return STRESS_CIRCULARS[max(in_force, default=min(STRESS_CIRCULARS))]


@dataclass(frozen=True)
class Params:
    liquidation_group_split: str = "PFI01_HP2"  # fixed income futures
    holding_period: int = 2  # days; also the number of subsamples
    confidence: float = 0.99  # VaR confidence level
    filtered_scenarios: int = 750  # 3 years of filtered historical scenarios
    ewma_lambda: float = 0.97  # decay of EWMA volatility (assumed)
    stress_scenarios: int = 255  # at most the most recent 255 stress period dates
    cba_window: int = 80  # moving window, in scenarios: about eight months
    cba_confidence: float = 0.95  # 5% of 80 scenarios = the 4 worst in each window
    outlier_threshold: float = 60
    outlier_window: int = 30


PARAMS = Params()
