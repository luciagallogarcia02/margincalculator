# Portfolio optimiser

Finds the DV01-neutral portfolio of bond futures with the highest expected return within a budget for initial margin. Expected returns, DV01s and position limits are supplied as inputs. The margin uses the repository's Prisma model.

## Run

```powershell
python -m portfolio_optimiser.run
```

## Methodology

The optimiser maximises expected annual return, subject to three constraints: initial margin must stay within the budget, net DV01 must be zero, and each future must stay within its position limit. Contracts are rounded to whole numbers after the search.

The search uses `scipy.optimize.differential_evolution`, which compares candidate portfolios by their return and margin. This method works with the model’s scenario-based margin, which changes in steps as positions change. The last future’s position is set to make the portfolio DV01-neutral; the search varies the other positions.

To show the return and margin trade-off, the model also creates 2,000 random DV01-neutral portfolios. Each is scaled to the optimal portfolio’s gross DV01, then compared by expected return and initial margin.

## Files

- `config.py` contains the default DV01s, expected yield changes, position limits, margin date and margin budget.
- `optimise.py` defines and solves the portfolio optimisation problem.
- `tradeoff_analysis.py` generates random portfolios and compares their return and margin with the optimal portfolio.
- `run.py` runs the optimiser, prints the summary and saves `summary.csv`, `tradeoff.png` and `positions.png` to `results/`.

## Assumptions & Limitations

- **DV01 neutrality:** the portfolio is neutral to a parallel yield move; expected returns come from relative yield views.
- **Expected returns are inputs.** The result depends on the views supplied, and the optimiser allocates most to the views that differ most.
- **The margin model is an input to the optimisation.** The optimiser uses this repository's Prisma model, including its volatility floor, stress period VaR and correlation break adjustment. It may favor positions where this model's margin differs from Eurex's; see the [margin validation results](../margincalculator/results/RESULTS.md).
- **The search is approximate.** Differential evolution is a global search but does not guarantee an exact optimum. Different seeds can produce slightly different portfolios with similar returns.
- **Rounding to whole contracts** can leave a small net DV01 and move margin slightly around the budget.
- The portfolio uses one margin date and is static; it does not model rolls, rebalancing or transaction costs beyond the margin model's liquidity component.
- The random comparison portfolios have no position limits. They show the range of return and margin trade-offs rather than only portfolios allowed by the optimiser's limits.

## Results

The default inputs, summary and charts are described in [results/RESULTS.md](results/RESULTS.md). Replace the example inputs in `config.py` with your own DV01s, expected yield changes, position limits and margin budget.
