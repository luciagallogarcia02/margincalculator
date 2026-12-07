# Validation results

The model’s initial margin for one long and one short contract of each instrument was compared with Eurex’s published figures in `inputs/data/Eurex_IM_Hist_OAT_UB_DU_OE_BTS_20240816.xlsx`. The comparison covers 2,139 dates from 2016-02-16 to 2024-08-16, or 15,307 position-days. Eurex’s short-position data begins on 2020-12-01.

## Summary

- **Mean absolute difference: 15.7%** (14.3% for longs and 18.7% for shorts). 38% of position-days are within 10% of Eurex and 65% within 20%. On average, the model is 10.8% below Eurex.
- **When stress period VaR sets both margins, DU and OE are within 0–8% of Eurex.** These instruments have prices across the stress dates, which suggests the stress-period calculation works reasonably well when the required history is available.
- **Missing stress history is an important source of difference for BTS and OAT.** Their futures began trading in 2010 and 2012, respectively, so many circular stress dates have no prices for them. Eurex’s method for filling those missing dates is not public.
- Other differences are consistent with features not captured by the model, particularly Eurex’s correlation break adjustment on single contracts.

## Charts

The charts compare the model’s margin with Eurex’s published margin for long and short positions. The model’s line turns dark red on dates when stress period VaR sets its margin.

![Long positions](validation_long.png)

![Short positions](validation_short.png)

## Difference by position

Difference is calculated as `ours / Eurex - 1`. “Stress sets ours” is the share of dates on which the model’s stress period VaR is larger than filtered historical VaR plus the correlation break adjustment.

| Position | Days | Mean | Mean absolute | Max absolute | Stress sets ours |
|---|---:|---:|---:|---:|---:|
| OAT long | 2,139 | -16.5% | 19.4% | 46.6% | 0% |
| UB long | 2,139 | -14.6% | 14.7% | 38.0% | 21% |
| DU long | 2,139 | -5.7% | 11.1% | 47.6% | 69% |
| OE long | 2,138 | -10.1% | 11.4% | 69.1% | 67% |
| BTS long | 2,138 | +1.3% | 14.9% | 164.9% | 61% |
| OAT short | 923 | -24.6% | 24.8% | 47.6% | 33% |
| UB short | 923 | -18.0% | 18.0% | 39.6% | 34% |
| DU short | 923 | -18.1% | 19.0% | 49.9% | 34% |
| OE short | 922 | -17.2% | 17.5% | 44.4% | 34% |
| BTS short | 923 | +3.6% | 14.4% | 31.2% | 93% |
| **All** | **15,307** | **-10.8%** | **15.7%** |  |  |

## Stress-period comparison and missing dates

Eurex publishes total margin rather than its individual components. When Eurex’s margin rate (margin divided by contract value) is flat and the model’s stress period VaR sets its margin, the results can be compared more directly. DU and OE, which have prices on every stress date, are within 0–8% of Eurex in these comparisons. BTS differs more, which points to its available stress dates as an important factor.

The circulars list about 240–250 stress dates. Many are from before BTS futures (first return 2010-10-20) and OAT futures (2012-04-18) existed. In the earlier circulars, only 28–64 stress dates were available for OAT and 125–183 for BTS, compared with about 240 for UB, DU and OE. By circular 014/24, the counts had risen to 152 for OAT and 214 for BTS. Eurex uses about 250 days for each instrument, but its method for filling unavailable dates is not public.

The available dates affect BTS and OAT differently:

- **BTS can be too high.** Its remaining dates are concentrated in the 2011–12 Italian crisis (65–78% of its available stress dates), so the stress quantile can land on large crisis moves.
- **OAT can be too low.** Its remaining dates in the earlier circulars are mostly quiet 2013–15 moves. Its stress VaR therefore does not set the model’s OAT long margin, while Eurex’s does. As later circulars added windows from 2022–23, when both futures traded, the missing share fell and the gaps narrowed.
- A portfolio holding OAT or BTS also loses older stress windows for its other instruments, because the model uses dates available to every instrument in the portfolio.

## Other sources of difference

- **Correlation break adjustment:** Eurex charges this adjustment on single contracts as well as portfolios. The model applies it only to offsets between instruments, so it is zero for a single contract. On 2024-08-16, this helps explain why the model is below Eurex when filtered historical VaR sets the margin.
- **Quantile steps:** on 2024-08-16, the 11th and 12th worst BTS long stress losses were 912.5 EUR and 716.0 EUR. Eurex’s margin was 913.2 EUR, close to the 11th loss. The model’s 95.01% quantile averaged across two subsamples falls between those losses, so the quantile step contributes to the difference.