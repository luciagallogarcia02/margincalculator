# margincalculator

Initial margin for a portfolio of government bond futures (OAT, UB, DU, OE, BTS), following the Eurex Clearing Prisma methodology as described in the 2014 brochure.

## Run

```powershell
python -m margincalculator.run
python -m margincalculator.validate
```

## Methodology

The model uses two-day price returns to build historical and stress scenarios. Historical returns are volatility-scaled using EWMA volatility. For each scenario, it calculates each position’s profit or loss and aggregates positions, allowing gains and losses to offset. VaR is calculated across two interleaved subsamples and averaged. Initial margin combines the market risk estimate, a correlation break adjustment and a liquidity risk component.

The main files in this folder are:

- `run.py` calculates initial margin for a portfolio on one date or across a date range.
- `preprocessing.py` checks prices and calculates returns.
- `scenarios.py` builds filtered historical and stress scenarios.
- `prisma.py` calculates scenario profit and loss, VaR, correlation break adjustment and liquidity risk.
- `config.py` contains model parameters and Eurex stress period settings.
- `validate.py` compares the model with Eurex’s published margin figures.

## Assumptions & Limitations

- **Outliers at 60 typical daily moves:** real crisis moves score at most 53 (BTS, May 2018) and the bad 2012 BTS prices score over 2,500, so 60 removes only bad data.
- **30 + 30 price window for outliers:** a median of 61 prices ignores up to 30 bad prices in a row (the bad BTS run lasted 28 days) and still follows real price trends.
- **EWMA λ = 0.97:** the RiskMetrics value (J.P. Morgan's risk methodology) for horizons beyond one day, with a one-month half-life.
- **Filtered historical VaR:** uses the latest 750 returns, a 99% confidence level, and a volatility floor at the 3-year average. Eurex floors volatility but doesn't publish the level. The 3-year average puts the filtered historical VaR within about 6% of Eurex's calculator, against 25–30% with no floor or a 10-year floor.
- **Stress period scenarios:** use the dates and quantile from the Eurex circular in force on the calculation date, with up to 255 available dates.
- **Stress period quantile:** the stress period VaR is a floor to stop margins shrinking too far in calm markets. Since stress dates are crisis days, a 99% VaR on them would set the floor too high. Eurex lowers the quantile to align the floor with a long-term target: a 99% VaR over at least 10 years. The exact recipe is not public; the model uses the circular’s published quantile (95.01% on 2024-08-16).
- **80-scenario correlation break window:** about 8 months (each subsample takes every second day), close to Eurex's example of 60. Of the windows tested (60, 80, 120), it brought the margin closest to Eurex's.
- **95% correlation break confidence:** Eurex's published level. In an 80-scenario window it rests on the 4 worst scenarios, where 99% would rest on less than one.
- **Correlation break adjustment:** Eurex's formula isn't public, so ours only charges for offsets between instruments that can break down. It does not apply an adjustment to a single instrument. Eurex also charges single contracts, so ours come out lower.
- **Missing stress dates left out:** stress dates before OAT (2012) or BTS (2010) existed are dropped, not filled, since Eurex's filling method isn't public. This can affect those instruments and portfolios that hold them.
- **Liquidity:** half a tick plus a price impact scaled by market capacity (about a day's volume), with no credit for hedges across futures. Eurex's exact formula is not public, so this is a simplification.
- The model does not include robust VaR scaling, cross-margining with swaps, time-to-expiry adjustments or the liquidity diversification factor.

## Validation

The validation compares the model’s margin for one long and one short contract of each future with Eurex’s published figures on available dates. It saves a CSV and comparison charts in `results/`. See [the validation results](results/RESULTS.md) for the analysis.
