import numpy as np, pandas as pd
from models import h1_trend, h2_income, h4a_event_study, h3_speed, holm
from pathshare import simulate_panel

def stage_panel(rng, slope, inter=0.0, n=60):
    rows = []
    for c in range(n):
        a = rng.normal(0, .5); low = c % 2
        for v in ("x", "y", "z"):
            for s, k in (("authorship", 0), ("patent", 1), ("product", 2)):
                rows.append((c, v, s, a + slope * k + inter * k * low + rng.normal(0, .5), low, rng.normal(), rng.normal()))
    return pd.DataFrame(rows, columns=["country", "virus", "stage", "y", "low", "rd", "researchers"])

def test_h1_recovers_slope():
    r = h1_trend(stage_panel(np.random.default_rng(0), -0.4)); assert abs(r["slope"] + 0.4) < 0.08 and r["p"] < 0.001

def test_h1_null():
    assert h1_trend(stage_panel(np.random.default_rng(1), 0.0))["p"] > 0.01

def test_h2_recovers_interaction():
    r = h2_income(stage_panel(np.random.default_rng(2), -0.2, inter=-0.3)); assert abs(r["interaction"] + 0.3) < 0.1

def test_event_study_flat_pretrend_and_effect():
    p = simulate_panel(np.random.default_rng(3), n_countries=200, effect=0.6, miss=0.0)
    r = h4a_event_study(p); assert r["pretrend_p"] > 0.01 and abs(r["by_year"][2]["estimate"] - 0.6) < 0.2

def test_h3_sign():
    rng = np.random.default_rng(4); rows = []
    for c in range(40):
        for y in range(2005, 2020):
            d = rng.uniform(10, 500); rows.append((c, y, 0.6 - 0.05 * np.log1p(d) + rng.normal(0, .05), d))
    r = h3_speed(pd.DataFrame(rows, columns=["country", "year", "domestic_share", "median_days"])); assert abs(r["coef"] + 0.05) < 0.01

def test_holm():
    assert np.allclose(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])

from models import h4b_staggered, h5_emergencies, product_access

def stag(rng, effect, n=150):
    rows = []
    for c in range(n):
        a = rng.normal(); g = [np.nan, 2010, 2014][c % 3]
        for y in range(2004, 2020):
            rows.append((c, y, a + 0.03 * (y - 2004) + (effect if g == g and y >= g else 0) + rng.normal(0, .4), g))
    return pd.DataFrame(rows, columns=["country", "year", "y", "g"])

def test_h4b_effect_and_null():
    r = h4b_staggered(stag(np.random.default_rng(5), 0.5), reps=100); assert abs(r["overall_att"] - 0.5) < 0.12 and r["p"] < 0.01
    assert abs(r["by_event_time"][-2]) < 0.15
    assert h4b_staggered(stag(np.random.default_rng(6), 0.0), reps=100)["p"] > 0.01

def test_h5():
    rng = np.random.default_rng(7); rows = []
    for c in range(80):
        for v in ("ebola", "zika", "dengue"):
            for y in range(2008, 2020):
                bump = 0.15 if (v == "ebola" and 2014 <= y <= 2016) or (v == "zika" and 2016 <= y <= 2018) else 0
                rows.append((c, v, y, 0.5 + bump + rng.normal(0, .1)))
    r = h5_emergencies(pd.DataFrame(rows, columns=["country", "virus", "year", "ext_share"]), {"ebola": 2014, "zika": 2016})
    assert abs(r["estimate"] - 0.15) < 0.04 and r["p"] < 0.001

def test_cox_direction():
    rng = np.random.default_rng(8); q = rng.integers(0, 5, 400); low = rng.integers(0, 2, 400)
    days = rng.exponential(300 * np.exp(-0.25 * q + 0.4 * low)); ev = (days < 900).astype(int)
    r = product_access(pd.DataFrame({"days": np.minimum(days, 900), "event": ev, "quartile": q, "low": low}))
    assert r["quartile_4"]["exp(coef)"] > 1.5 and r["low"]["exp(coef)"] < 1
