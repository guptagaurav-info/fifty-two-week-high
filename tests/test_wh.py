import numpy as np, pandas as pd
from wh.pipeline import newey_west_t, stats, books


def test_newey_west_equals_plain_t_with_zero_lags():
    r = np.array([0.01, -0.02, 0.03, 0.00, 0.015, -0.005])
    assert np.isclose(newey_west_t(r, 0), r.mean() / np.sqrt(((r - r.mean()) ** 2).mean() / len(r)))


def test_stats_basics():
    x = pd.Series([0.01, -0.02, 0.03, 0.0] * 12, index=pd.date_range("2010-01-31", periods=48, freq="ME"))
    s = stats(x)
    assert s["n_months"] == 48 and s["max_dd"] <= 0 and s["worst_month"] == -0.02


def test_books_sorts_and_charges_costs():
    d = pd.date_range("2010-01-31", periods=2, freq="ME")
    p = pd.DataFrame({"date": np.repeat(d, 10), "symbol": list("abcdefghij") * 2,
                      "pth": list(np.linspace(0.5, 1, 10)) * 2, "fwd": list(np.linspace(-0.05, 0.05, 10)) * 2})
    b = books(p, "pth")
    assert b.L_g.iloc[0] > 0 > b.S_g.iloc[0]                    # top PTH names got the higher returns here
    assert np.isclose(b.L_to.iloc[0], 1.0)                      # first month buys the whole book
    assert b.LS.iloc[0] < b.LS_g.iloc[0]                        # both legs pay costs
