"""Everything the optimiser takes: the futures with their DV01s and expected returns, and the settings."""
from dataclasses import asdict, dataclass, field
from functools import cached_property
from pathlib import Path

import pandas as pd

RESULTS_DIR = Path(__file__).resolve().parent / "results"


@dataclass(frozen=True)
class Future:
    """One future of the universe."""

    dv01: float  # EUR per bp per contract
    expected_return: float  # bp of yield over a year
    max_contracts: int = 5_000  # largest position, long or short


@dataclass(frozen=True)
class Inputs:
    """Everything the optimiser takes. Change any of it, e.g. Inputs(margin_budget=2_000_000)."""

    futures: dict = field(default_factory=lambda: {
        "BTS": Future(dv01=23, expected_return=35),  # Short-Term Euro-BTP
        "DU": Future(dv01=19, expected_return=30),  # Euro-Schatz
        "OE": Future(dv01=45, expected_return=20),  # Euro-Bobl
        "OAT": Future(dv01=90, expected_return=10),  # Euro-OAT
        "UB": Future(dv01=330, expected_return=-5),  # Euro-Buxl
    })
    as_of: str = "2024-08-16"  # margin date: the last date of the price history
    margin_budget: float = 1_000_000  # EUR of initial margin the portfolio may use
    random_portfolios: int = 2_000  # DV01-neutral portfolios drawn for the trade-off chart
    seed: int = 0  # the same search and the same random portfolios on every run

    @cached_property
    def universe(self) -> pd.DataFrame:
        """The futures as a table, built once: one row per future, columns dv01, expected_return, max_contracts."""
        return pd.DataFrame.from_dict(
            {name: asdict(f) for name, f in self.futures.items()}, orient="index")
