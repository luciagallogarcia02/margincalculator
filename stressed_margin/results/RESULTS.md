# Stressed margin results

`inputs/portfolio/portfolio.csv` held unchanged for one month (21 trading days) after 2024-08-16, with 400 simulated months per shock.

**Portfolio** OAT +230, UB −80, DU +940, OE −380, BTS +600: each position needs about 0.5m EUR of margin on its own; together they need 0.89m, because the shorts (UB, OE) offset the longs. Initial margin today: 891,768 EUR.

## Summary

In EUR m (`summary.csv`). Peaks are 99% quantiles across the 400 paths of each shock.

| Shock | IM in 1 month (median) | Peak IM increase | Peak IM increase (%) | Peak variation margin | Cash buffer |
|---|---:|---:|---:|---:|---:|
| Today's market | 0.90 | 0.18 | 20% | 1.07 | 1.09 |
| Volatility x2 | 0.97 | 0.91 | 102% | 2.14 | 2.48 |
| Volatility x3 | 1.22 | 1.71 | 191% | 3.22 | 4.36 |
| Correlations halved | 0.91 | 0.30 | 34% | 2.15 | 2.64 |
| Correlations to 0 | 0.92 | 0.32 | 36% | 2.24 | 2.47 |
| Simulated crisis | 1.50 | 2.47 | 277% | 7.13 | 8.84 |

## Charts

One panel per shock. On each day, the blue line is the median initial margin of the 400 paths and the band runs from the 1% to the 99% path; the dashed line is today's margin. The band's edges are each day's quantiles, so they can come from different paths on different days.

![Initial margin over the month, median and 1% to 99% of paths](margin_fan.png)

![Cash buffer per shock](cash_buffer.png)

## What the results say

1. **The cash buffer at 99% is 1.1m EUR in today's market**, 1.2 times today's initial margin. It is 2.5m if volatility doubles and 4.4m if it triples, about 2.5m if correlations are halved or dropped to 0, and 8.8m in the simulated crisis: ten times today's initial margin.
2. **Most of the cash is variation margin, not a higher initial margin.** In every shock the peak variation margin is larger than the peak margin increase: in today's market, 1.07m against 0.18m. A buffer sized on the initial margin alone would miss most of the cash need.
3. **Lower correlations break the hedges, but barely move the margin.** With correlations halved or at 0 the shorts stop offsetting the longs: the variation margin doubles, to about 2.2m, while the margin rises 2–4%. 
4. **The volatility floor absorbs the first rise in volatility.** At twice today’s volatility, EWMA volatility reaches about 1.55× today’s level by day 21. That is above the floor for UB, DU and OE, at the floor for OAT, and below it for BTS. The median margin rises 9%. At three times today’s volatility, EWMA reaches about 2.19× today’s level, above every instrument’s floor, and the median margin rises 36%.
5. **In the simulated crisis the margin can first fall below today's.** 206 of the 400 paths dip below 0.89m on some day, mostly in the first days (to 0.76m at 1%, on day 6). Every instrument starts under its volatility floor, and with correlations at 0 one can cross its floor alone. When that is OE, the main short, its scenarios grow while the longs' do not: it offsets more of the longs and the filtered historical VaR falls. On today's date, OE's volatility alone x1.5 lowers the margin 21%, one long's x2 raises it 45–61%, and all x2 doubles it. Filtering rescales each instrument separately and keeps the historical co-movements, so the model still counts on OE to hedge the longs. The dip fades as the other volatilities cross their floors: by day 15, 6 paths are below today. It does not lower the cash buffer, which comes from each path's worst days.
