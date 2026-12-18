# Pre-registration: do stocks near their 52-week high keep winning?

Committed before any result was computed (daily build, 18 Dec 2026).

## Question
George and Hwang (2004, *Journal of Finance*) found that US stocks trading close to their 52-week high went on to beat stocks far below it, and that this "52-week-high" signal explained much of price momentum while suffering fewer reversals. The usual explanation is anchoring: investors treat the 52-week high as a reference point and under-react to news that pushes a stock towards it. More than twenty years after publication, does the signal still work among large, liquid US stocks, and is it a better momentum signal than the classic 12-month return?

## Data (real, public, checksum-pinned)
- defeatbeta Yahoo Finance mirror on Hugging Face (ODC-BY): split-adjusted daily closes and volumes, cash dividends, 3-month Treasury bill yields.
- Universe: each calendar year, the 500 US-listed stocks with the highest average daily dollar volume in the previous year (at least 200 trading days), price above $5 at formation. The mirror's coverage of delisted stocks is not documented, so survivorship bias cannot be ruled out.

## Construction
- At each month-end t: PTH = close(t) / highest close over the previous 252 trading days (including t). Requires 252 days of history.
- Classic momentum (MOM): total return from month-end t−12 to t−1 (skipping the most recent month).
- Each month, stocks are sorted into the top 30% and bottom 30% of each signal; equal-weight portfolios held for one month; total returns with dividends.
- Trading cost: 10 basis points per unit of one-way turnover, applied to each leg.
- Main window: Jan 2005 – Nov 2026 (after publication). Jan 2002 – Dec 2004 reported descriptively.

## Hypotheses (Jan 2005 – Nov 2026, after costs)
- H1 (does it still work): the 52-week-high long-short portfolio (top 30% minus bottom 30%) has a positive mean monthly return with a Newey-West t-statistic above 2 (6 lags).
- H2 (better than momentum): its Sharpe ratio exceeds that of the 12-month momentum long-short portfolio.
- H3 (fewer crashes): its worst monthly return is less severe than the momentum long-short's worst month.
- H4 (long-only use): the top-30% 52-week-high portfolio beats the equal-weight universe by more than 1 percentage point a year (compound return).

## Also reported (descriptive)
Returns by year and in the 2009 and 2020 rebounds; correlation between the two signals' long-short returns; the long and short legs separately; results before costs.

## What would change the conclusion
If H1 fails, the 52-week-high effect did not survive publication in large US stocks. If H1 holds but H2 fails, it is no better than plain momentum. Any change after results will be listed in the README as a deviation.
