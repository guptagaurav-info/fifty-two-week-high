"""Universe, monthly signals (52-week-high ratio, 12-1 momentum) and next-month total returns."""
import duckdb, numpy as np, pandas as pd
RAW = "data/raw/"
N_UNI, END = 500, "2026-11-30"


def universe(first=2001, last=2026):
    c = duckdb.connect()
    dv = c.sql(f"""select symbol, cast(substr(report_date,1,4) as int) yr, avg(cast(close as double)*volume) dv, count(*) n
                   from '{RAW}stock_prices.parquet' where close > 0 and volume > 0 and report_date >= '{first-1}-01-01' group by 1, 2""").df()
    dv = dv[dv.n >= 200]; dv["rk"] = dv.groupby("yr").dv.rank(ascending=False)
    u = dv[dv.rk <= N_UNI][["symbol", "yr"]].copy(); u["yr"] += 1          # membership for the following year
    return u[(u.yr >= first) & (u.yr <= last)]


def daily(symbols, start="1999-01-01"):
    c = duckdb.connect(); c.register("s", pd.DataFrame({"symbol": sorted(set(symbols))}))
    px = c.sql(f"""select p.symbol, cast(report_date as date) d, cast(close as double) c from '{RAW}stock_prices.parquet' p join s using(symbol)
                   where report_date >= '{start}' and report_date <= '{END}' and close > 0""").df()
    dv = c.sql(f"""select d.symbol, cast(report_date as date) d, sum(cast(amount as double)) a from '{RAW}stock_dividend_events.parquet' d
                   join s using(symbol) group by 1, 2""").df()
    P = px.pivot(index="d", columns="symbol", values="c").sort_index(); P.index = pd.to_datetime(P.index)
    D = dv.pivot(index="d", columns="symbol", values="a"); D.index = pd.to_datetime(D.index)
    D = D.reindex(P.index).reindex(columns=P.columns).fillna(0.0)
    bad = D > 0.25 * P.shift(1)                                              # data-quality guard: a cash dividend above 25% of the prior close is a feed error
    D = D.mask(bad, 0.0)
    tri = ((P + D) / P.shift(1)).where(P.notna() & P.shift(1).notna()).fillna(1.0).cumprod().where(P.notna())
    r = P / P.shift(1)
    jump = ((r > 5) | (r < 0.2)).astype(float)                              # data-quality guard: a one-day 5x move is a feed error
    return P, tri, jump


def monthly_panel():
    u = universe(); P, TRI, J = daily(u.symbol.unique())
    hi = P.rolling(252, min_periods=252).max()
    me = P.resample("ME").last().index
    last = P.index.to_series().resample("ME").last()                       # last trading day of each month
    Pm, Hm, Tm = P.loc[last.values], hi.loc[last.values], TRI.loc[last.values]
    Pm.index = Hm.index = Tm.index = last.index
    jb = J.rolling(260, min_periods=1).max().loc[last.values]; jb.index = last.index      # feed error in the signal window
    jf = J[::-1].rolling(25, min_periods=1).max()[::-1].loc[last.values]; jf.index = last.index  # or the holding month
    badm = (jb > 0) | (jf > 0)
    pth = Pm / Hm
    mom = Tm.shift(1) / Tm.shift(12) - 1                                    # t-12 to t-1
    fwd = Tm.shift(-1) / Tm - 1                                             # next month's total return
    rows = []
    for dt in pth.index:
        yr = dt.year
        mem = set(u.loc[u.yr == yr, "symbol"])
        if not mem or dt >= pd.Timestamp(END):
            continue
        d = pd.DataFrame({"pth": pth.loc[dt], "mom": mom.loc[dt], "fwd": fwd.loc[dt], "px": Pm.loc[dt], "bad": badm.loc[dt]})
        d = d[d.index.isin(mem) & (d.px > 5)].dropna(subset=["pth", "fwd"])
        d["date"] = dt; rows.append(d.reset_index().rename(columns={"index": "symbol", "symbol": "symbol"}))
    p = pd.concat(rows, ignore_index=True)
    p.attrs["n_excluded"] = int(p.bad.sum())
    return p[~p.bad.astype(bool)].drop(columns="bad").reset_index(drop=True)
