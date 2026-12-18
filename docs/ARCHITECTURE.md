# Architecture

| Module | Role |
|---|---|
| `wh/ingest.py` | Fetches the defeatbeta mirror parquets (prices, dividends, bill yields) and pins sha256 checksums |
| `wh/panel.py` | Builds the yearly top-500 universe by prior-year dollar volume, daily total-return indices, the month-end 52-week-high ratio (PTH) and 12-1 momentum, next-month returns, and the feed-error guard |
| `wh/pipeline.py` | Sorts into top and bottom 30%, equal-weights, tracks drift and one-way turnover, charges 10 bp per unit of turnover on each leg, and writes `reports/metrics.json`, the monthly books and figures |
| `tests/` | Unit checks for the Newey-West t, summary statistics and the portfolio sort and cost logic |

Dates in `reports/books_*.csv` are formation month-ends; each row's return is earned over the following month.
