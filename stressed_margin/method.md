# Stressed margin over one month

Estimates how initial margin and cash needs change when a portfolio is held unchanged for one month (21 trading days) after 2024-08-16 under hypothetical market shocks. It uses the repository's Prisma margin model.

## Run

```powershell
python -m stressed_margin.run
```

## Methodology

For each shock, the model simulates 400 months of daily returns and applies them to the 2024-08-16 prices. It recalculates initial margin each day and calculates daily variation margin from price changes. The peak cash need on each simulated path is:

```text
cash need = (initial margin - initial margin today) + variation margin paid since today
```

The reported cash buffer is the 99th percentile of each shock's peak cash needs. Other reported measures include median initial margin on day 21, peak initial margin increase and peak variation margin. The cash buffer is calculated from each path's daily combined cash need, so it is not the sum of the peak initial margin increase and peak variation margin.

The shocks change volatility, correlations, or both:

| Shock | Volatility | Correlations |
|---|---|---|
| Today's market | Today's | Today's |
| Volatility x2 | x2 | Today's |
| Volatility x3 | x3 | Today's |
| Correlations halved | Today's | x0.5 |
| Correlations to 0 | Today's | 0 |
| Simulated crisis | x3 | 0 |

## Files

- `config.py` sets the horizon, confidence level, shocks, number of paths, Student-t degrees of freedom and random seed.
- `paths.py` simulates daily returns for each shock and converts them to prices.
- `buffer.py` recalculates margin and cash needs along each path, summarizes the results and creates the charts.
- `run.py` runs the shocks, prints the summary and saves `summary.csv`, `margin_fan.png` and `cash_buffer.png` to `results/`.

## Assumptions & Limitations

- **One month is 21 trading days.**
- **The portfolio is held unchanged.** There are no rolls or position reductions. The September 2024 roll falls within the simulated month; as with historical roll days, the return across the roll is not used as a scenario.
- **The shocks are hypothetical and start on day one.** Real volatility may build over time, and the scenarios do not replay a specific historical month. Correlation shocks only represent directional divergence in general; they do not specify which yields rise or fall.
- **Returns use a Student-t distribution with 4 degrees of freedom.** One multivariate draw is used per day across instruments, so large moves can occur together. Draws are scaled to keep variance at today's level, adjusted by the shock.
- **Volatility and correlations use the model's EWMA estimates (λ = 0.97).** The same random draws are used across shocks to make comparisons more consistent. Halving correlations scales each pair's correlation by 0.5; zero correlation sets them to zero.
- **There are 400 paths per shock.** This makes the 99% quantile depend on roughly the 4th and 5th worst paths.
- **The liquidity component only changes through its VaR part.** The half-tick bid-ask cost and market capacity stay fixed, even though spreads may widen and market depth may fall in a crisis.


## Results

The results for the default portfolio, including the summary table and charts, are in [results/RESULTS.md](results/RESULTS.md).
