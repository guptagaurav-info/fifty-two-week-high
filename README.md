# Do stocks near their 52-week high keep winning? The George-Hwang signal in large US stocks, 2005–2026

A stock's 52-week high is one of the most-watched numbers in markets. George and Hwang (2004, *Journal of Finance*) found that US stocks trading close to it went on to beat stocks far below it, that the signal explained much of price momentum, and that it suffered fewer reversals. The usual explanation is anchoring: investors treat the high as a reference point and are slow to react to news that pushes a stock towards it. This project tests the signal after publication, from January 2005 to November 2026, among the 500 most-traded US stocks each year, against classic 12-month momentum. The tests were fixed in advance ([PREREGISTRATION.md](PREREGISTRATION.md)).

## Results

- **As a long-short trade, it did not survive publication.** Buying the 30% of stocks closest to their 52-week high and shorting the 30% furthest below it earned 2.0% a year on average after costs, with a Newey-West t-statistic of 0.47, far below the 2 required. Compounded, $1 became $1.02 over 22 years. Classic 12-month momentum did slightly better ($1.16, Sharpe ratio 0.13 against 0.11), and the two books' monthly returns were 0.76 correlated.
- **It crashed with momentum, not instead of it.** Both long-short books lost about 34% in April 2009, the rebound month after the March low, and about half their value from March to May 2009. The 52-week-high book's worst fall was 65% against 57% for momentum. In the 2020 rebound (April to June) it lost 7.7% while momentum was flat.
- **The long-only side was useful.** The 30% of stocks nearest their high compounded at 10.8% a year against 9.5% for all 500 equal-weighted, with lower volatility (13.8% against 17.8%), a beta of 0.69 to the universe and a smaller worst month (−16.2% against −22.7%). $1 became $9.36 against $7.23.

Pre-registered hypotheses: **H1** long-short mean positive with t above 2: **rejected** (t 0.47). **H2** Sharpe above momentum's: **rejected** (0.11 vs 0.13). **H3** worst month less severe than momentum's: **rejected** (−34.0% vs −33.7%). **H4** top 30% beats the equal-weight universe by more than 1 point a year, compounded: **holds** (10.8% vs 9.5%, a 1.3-point gap).

![Growth of $1](reports/figures/growth.png)

![Drawdowns](reports/figures/drawdown.png)

| Feb 2005 – Nov 2026, after costs | Return a year (compound) | Volatility | Return ÷ volatility | Worst month | Worst fall | $1 became |
|---|---|---|---|---|---|---|
| 52-week high, long-short | 0.1% | 18.8% | 0.11 | −34.0% | −65% | $1.02 |
| 12-1 momentum, long-short | 0.7% | 17.0% | 0.13 | −33.7% | −57% | $1.16 |
| 52-week high, top 30% only | 10.8% | 13.8% | 0.81 | −16.2% | −46% | $9.36 |
| 12-1 momentum, top 30% only | 10.3% | 17.9% | 0.64 | −21.6% | −54% | $8.46 |
| All 500, equal weight | 9.5% | 17.8% | 0.60 | −22.7% | −56% | $7.23 |

Return ÷ volatility uses the arithmetic mean and no risk-free deduction (the long-short books are self-financing). Before costs, the long-short books compounded at 0.8% (52-week high) and 1.2% (momentum) a year. The 52-week-high long leg turned over about 4.0 times a year against 2.7 for momentum. The 52-week-high long-short beat momentum in 10 of 22 calendar years.

In the three years before the main window (2002–2004, descriptive only), the 52-week-high long-short lost 3.0% a year on average and its long-only side trailed the universe by 3 points a year.

## The commercial case

| Element | What it is |
|---|---|
| Who pays | Wealth platforms and RIAs choosing momentum or "quality momentum" ETFs; factor-ETF product teams; family offices running a systematic US equity sleeve |
| The problem | Momentum products are marketed on long-short academic evidence; after publication the long-short spread in large US stocks was close to zero after costs, while the useful effect sat in the long-only side as lower volatility |
| The product | A momentum signal review: the client's signal and its long-only sleeve against the 52-week-high and 12-1 signals, the equal-weight universe and crash months, on the same universe and costs |
| Proof | 22 years after publication, 151,370 stock-months, design fixed in advance, checksum-pinned data, unit-tested code |
| Build vs buy | This repository plus the client's holdings or index rules; one to two weeks per review |
| Pricing logic | Illustrative: $15–30k per review. On a $100m sleeve, the 1.3-point compound gap is about $1.3m a year, before any change in risk |
| Adoption risk | The long-only gap is one 22-year sample and may reflect lower risk rather than skill; survivorship bias in the data cannot be ruled out |
| KPI | No momentum sleeve kept unless its live record beats the equal-weight universe on return per unit of risk |

## Method

1. Data: defeatbeta Yahoo Finance mirror on Hugging Face (ODC-BY): split-adjusted daily closes and volumes, and cash dividends (`make ingest`, sha256 pinned).
2. Universe: each calendar year, the 500 US-listed stocks with the highest average daily dollar volume in the previous year (at least 200 trading days); price above $5 at formation.
3. Signals at each month-end: PTH = close divided by the highest close over the previous 252 trading days; MOM = total return from month-end t−12 to t−1.
4. Portfolios: top 30% and bottom 30% of each signal, equal-weighted, held one month, total returns with dividends. Costs of 10 basis points per unit of one-way turnover on each leg, with weights drifting between rebalances.
5. Statistics: annualised mean, volatility, Newey-West t-statistic (6 lags), worst month, worst fall from peak, compound growth. Main window: formations January 2005 to October 2026 (262 months of returns, February 2005 to November 2026).

**Deviations from the pre-registration** (both added after seeing the data, both data-quality guards):
- One-day price moves above 5x or below 0.2x are treated as feed errors: the stock is excluded in any month where such a move falls in its 52-week signal window or its holding month. This removed 64 of 151,434 stock-months. The trigger was a Paramount (PARA) series that jumps from $57 to $101,500 on 12 February 2021; without the guard one stock-month shows a 210,000% return.
- Cash dividends above 25% of the prior close are treated as feed errors and ignored.

```mermaid
flowchart LR
  A["defeatbeta prices and dividends (sha256 pinned)"] --> B["Top 500 by prior-year dollar volume, price above $5"]
  B --> C["Month-end signals: 52-week-high ratio and 12-1 momentum"]
  C --> D["Top 30% and bottom 30%, equal weight, one-month hold"]
  D --> E["10 bp per unit of one-way turnover, each leg"]
  E --> F["Long-short and long-only books, 2005 to 2026"]
  F --> G["Verdict: four tests fixed in advance"]
```

## Run it

```
pip install -r requirements.txt
make ingest
make run     # a few minutes
make test
```

## Limits

- The data mirror's coverage of delisted stocks is not documented, so survivorship bias cannot be ruled out; it would flatter the long-only results more than the long-short ones.
- The universe is large, liquid stocks; the original study used all NYSE, AMEX and Nasdaq stocks, where the effect may be stronger among small caps.
- One construction: 30% cut-offs, one-month holding, equal weights. George and Hwang also tested six-month holding periods.
- Short-selling costs and borrow availability are not modelled.
- The lower volatility of the long-only side may be a risk effect rather than a return effect; this project does not adjust for factor exposures.

## Sources

Data
- defeatbeta Yahoo Finance mirror on Hugging Face, ODC-BY: daily prices, volumes and cash dividends for US-listed stocks.

Research referenced
- George, T. J. and Hwang, C.-Y. (2004). "The 52-Week High and Momentum Investing." *Journal of Finance* 59(5), 2145–2176.
- Jegadeesh, N. and Titman, S. (1993). "Returns to Buying Winners and Selling Losers." *Journal of Finance* 48(1), 65–91.

Independent research on public data, not investment advice. Code, analysis, charts and text were produced with AI assistance (Claude, by Anthropic) and reviewed by Gaurav Gupta.
