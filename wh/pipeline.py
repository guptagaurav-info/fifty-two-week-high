"""Run the pre-registered test: 52-week-high vs 12-1 momentum, top/bottom 30%, monthly, after costs."""
import json, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from .panel import monthly_panel
COST, Q = 0.0010, 0.30
MAIN = ("2005-01-01", "2026-11-30")


def newey_west_t(r, lags=6):
    r = np.asarray(r, float); n = len(r); m = r.mean(); e = r - m
    s = e @ e / n
    for l in range(1, lags + 1):
        s += 2 * (1 - l / (lags + 1)) * (e[l:] @ e[:-l] / n)
    return float(m / np.sqrt(s / n))


def books(p, sig):
    out = {}; prev = {"L": pd.Series(dtype=float), "S": pd.Series(dtype=float), "U": pd.Series(dtype=float)}
    rows = []
    for dt, g in p.dropna(subset=[sig]).groupby("date"):
        g = g.set_index("symbol"); lo, hi = g[sig].quantile(Q), g[sig].quantile(1 - Q)
        legs = {"L": g.index[g[sig] >= hi], "S": g.index[g[sig] <= lo], "U": g.index}
        rec = {"date": dt}
        for k, names in legs.items():
            w = pd.Series(1.0 / len(names), index=names)
            first = prev[k].empty
            to = 1.0 if first else 0.5 * float(w.sub(prev[k], fill_value=0).abs().sum())   # one-way turnover
            gross = float((w * g.loc[names, "fwd"]).sum())
            rec[k + "_g"], rec[k + "_to"] = gross, to
            rec[k] = gross - COST * to
            drift = w * (1 + g.loc[names, "fwd"]); prev[k] = drift / drift.sum()
        rows.append(rec)
    d = pd.DataFrame(rows).set_index("date")
    d["LS_g"] = d["L_g"] - d["S_g"]; d["LS"] = d["LS_g"] - COST * (d["L_to"] + d["S_to"])   # both legs pay costs
    return d


def stats(r):
    r = pd.Series(r).dropna(); ann = r.mean() * 12; vol = r.std() * np.sqrt(12)
    eq = (1 + r).cumprod(); dd = (eq / eq.cummax() - 1).min()
    cagr = float(eq.iloc[-1] ** (12 / len(r)) - 1)
    return {"ann_mean": float(ann), "cagr": cagr, "growth_of_1": float(eq.iloc[-1]), "ann_vol": float(vol), "sharpe": float(ann / vol) if vol else None,
            "nw_t": newey_west_t(r.values), "worst_month": float(r.min()), "worst_month_date": str(r.idxmin().date()),
            "max_dd": float(dd), "n_months": int(len(r))}


def run(out="reports"):
    os.makedirs(out + "/figures", exist_ok=True)
    p = monthly_panel()
    W, M = books(p, "pth"), books(p, "mom")
    win = lambda d, a, b: d.loc[a:b]
    res = {"universe_stock_months": int(len(p)), "excluded_feed_errors": p.attrs.get("n_excluded"), "periods": {}}
    for name, (a, b) in {"main": MAIN, "descriptive_2002_2004": ("2002-01-01", "2004-12-31")}.items():
        w, m = win(W, a, b), win(M, a, b)
        res["periods"][name] = {
            "52wh_long_short": stats(w.LS), "mom_long_short": stats(m.LS),
            "52wh_long_short_gross": stats(w.LS_g), "mom_long_short_gross": stats(m.LS_g),
            "52wh_long_only": stats(w.L), "mom_long_only": stats(m.L), "universe_ew": stats(w.U),
            "turnover_52wh_L": float(w.L_to.iloc[1:].mean() * 12), "turnover_mom_L": float(m.L_to.iloc[1:].mean() * 12),
            "corr_52wh_mom_ls": float(w.LS.corr(m.LS)),
            "52wh_lo_excess_vs_univ": float(((1 + w.L).prod()) ** (12 / len(w)) - ((1 + w.U).prod()) ** (12 / len(w))),
            "rebound_2009_mar_may": {"52wh": float((1 + w.LS.loc["2009-02":"2009-04"]).prod() - 1) if len(w.loc["2009-02":"2009-04"]) else None,
                                     "mom": float((1 + m.LS.loc["2009-02":"2009-04"]).prod() - 1) if len(m.loc["2009-02":"2009-04"]) else None},
            "rebound_2020_apr_jun": {"52wh": float((1 + w.LS.loc["2020-03":"2020-05"]).prod() - 1) if len(w.loc["2020-03":"2020-05"]) else None,
                                     "mom": float((1 + m.LS.loc["2020-03":"2020-05"]).prod() - 1) if len(m.loc["2020-03":"2020-05"]) else None}}
    mm = res["periods"]["main"]
    res["hypotheses"] = {
        "H1_52wh_ls_positive_t2": bool(mm["52wh_long_short"]["ann_mean"] > 0 and mm["52wh_long_short"]["nw_t"] > 2),
        "H2_52wh_sharpe_gt_mom": bool(mm["52wh_long_short"]["sharpe"] > mm["mom_long_short"]["sharpe"]),
        "H3_52wh_worst_less_severe": bool(mm["52wh_long_short"]["worst_month"] > mm["mom_long_short"]["worst_month"]),
        "H4_long_only_beats_univ_1pt_compound": bool(mm["52wh_lo_excess_vs_univ"] > 0.01)}
    # calendar-year and 2009 crash detail (descriptive)
    w, m = win(W, *MAIN), win(M, *MAIN)
    res["by_year_ls"] = {str(y): {"52wh": float((1 + g.LS).prod() - 1), "mom": float((1 + m.loc[g.index].LS).prod() - 1)} for y, g in w.groupby(w.index.year)}
    json.dump(res, open(out + "/metrics.json", "w"), indent=2)
    W.to_csv(out + "/books_52wh.csv"); M.to_csv(out + "/books_mom.csv")
    # figures: plot each return at the end of the month it was earned
    w, m = w.copy(), m.copy(); w.index = w.index + pd.offsets.MonthEnd(1); m.index = m.index + pd.offsets.MonthEnd(1)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    f, ax = plt.subplots(figsize=(9, 4.5))
    for s, lab, c in [(w.LS, "52-week-high long-short", "#1f4e79"), (m.LS, "12-1 momentum long-short", "#c0504d")]:
        ax.plot((1 + s).cumprod(), label=lab, color=c, lw=1.6)
    ax.plot((1 + w.L).cumprod() / (1 + w.U).cumprod(), label="52WH top 30% relative to all 500", color="#b8860b", lw=1.2, ls="--")
    ax.set_yscale("log"); ax.set_yticks([0.6, 0.8, 1, 1.25, 1.5]); ax.set_yticklabels(["$0.60", "$0.80", "$1.00", "$1.25", "$1.50"]); ax.minorticks_off()
    ax.axhline(1, color="#888", lw=0.6); ax.set_title("Growth of $1, after 10 bp costs, Jan 2005 - Nov 2026"); ax.legend(frameon=False); f.tight_layout()
    f.savefig(out + "/figures/growth.png", dpi=150); plt.close(f)
    f, ax = plt.subplots(figsize=(9, 3.5))
    for s, lab, c in [(w.LS, "52-week high", "#1f4e79"), (m.LS, "Momentum", "#c0504d")]:
        eq = (1 + s).cumprod(); ax.fill_between(eq.index, eq / eq.cummax() - 1, 0, alpha=0.35, color=c, label=lab)
    ax.set_title("Drawdown of the long-short books"); ax.legend(frameon=False, loc="lower left"); f.tight_layout()
    f.savefig(out + "/figures/drawdown.png", dpi=150); plt.close(f)
    return res


if __name__ == "__main__":
    r = run(); print(json.dumps({k: r[k] for k in ("hypotheses", "excluded_feed_errors")}, indent=1))
