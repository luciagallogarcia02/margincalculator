# Portfolio optimiser results

The DV01-neutral portfolio with the best expected return per EUR of initial margin on 2024-08-16, for the default `Inputs` in `config.py`, with a margin budget of 1m EUR. 

## Inputs

The DV01s are rough and the views made up, to show how the optimiser works: replace them with yours.

| Future | DV01 (EUR per bp per contract) | Expected yield fall over a year (bp) | Max contracts |
|---|---:|---:|---:|
| DU (Euro-Schatz) | 19 | 30 | 5,000 |
| BTS (Short-Term Euro-BTP) | 23 | 35 | 5,000 |
| OE (Euro-Bobl) | 45 | 20 | 5,000 |
| OAT (Euro-OAT) | 90 | 10 | 5,000 |
| UB (Euro-Buxl) | 330 | -5 | 5,000 |

The views are a steepener: front-end yields fall the most, Buxl yields rise.

## Summary

`summary.csv`, in EUR unless stated.

| Optimal portfolio | Value |
|---|---:|
| DU contracts | +489 |
| BTS contracts | +1,063 |
| OE contracts | +63 |
| OAT contracts | -62 |
| UB contracts | -94 |
| Net DV01 (EUR per bp) | -25 |
| Gross DV01 (EUR per bp) | 73,175 |
| Expected return | **1,290,445** |
| Initial margin | 999,752 |
| Return / margin | **1.29** |
| Filtered historical VaR | 801,914 |
| Correlation break adjustment | 174,453 |
| Stress period VaR | 538,259 |
| Liquidity | 23,384 |

It uses the whole budget; the net DV01 left is from rounding to whole contracts.

## Charts

Each dot is a DV01-neutral portfolio: 2,000 random ones in grey, the optimal one in blue, all scaled to the optimal one's gross DV01 (73,175 EUR per bp), the same size of positions. The line from 0 through the optimal one has a slope of 1.29, its return per EUR of margin: a dot above it would earn more per EUR of margin, and none does.

![Expected return and margin of DV01-neutral portfolios](tradeoff.png)

![Positions of the optimal portfolio, in DV01](positions.png)

## What the results say

1. **The optimiser beats every random portfolio.** It earns 1.29 EUR a year per EUR of initial margin. None of the 2,000 random portfolios earns more at the same margin: the best earns 1.26m.
2. **It trades the view: long the front end, short the Buxl.** In DV01, it is long 24.4k EUR per bp of BTS and 9.3k of DU against 31.0k short of UB. It keeps OE and OAT small and puts the most into BTS, the largest view.
3. **The margin is not in proportion to size.** At the same gross DV01, the random portfolios need 0.30m to 1.10m of initial margin (1% to 99%): a factor of 3.7. The DV01 of a portfolio says little about the margin it uses.
4. **At the same size, the portfolios that earn more need more margin** (correlation 0.78 across the random portfolios): the most profitable positions here are the ones the margin charges most for, so the optimiser has to weigh return against the margin itself. 7 random portfolios earn more than the optimal one at this size (up to 1.40m), but they need 1.04m to 1.26m of margin, over the budget; sized to the budget, they earn 1.26m at most.
