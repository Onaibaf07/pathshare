import numpy as np, pandas as pd
from pathshare import retention_ratio, did_contrast, simulate_panel, power

def test_ratio_proportional_is_one():
    df = pd.DataFrame({"country": ["A", "B"], "virus": ["x", "x"], "year": [2000, 2000], "data_n": [30, 70], "benefit_n": [3, 7]})
    assert np.allclose(retention_ratio(df)["ratio"], 1.0)

def test_ratio_below_one_when_capture_external():
    df = pd.DataFrame({"country": ["A", "B"], "virus": ["x", "x"], "year": [2000, 2000], "data_n": [50, 50], "benefit_n": [1, 9]})
    r = retention_ratio(df).set_index("country")["ratio"]
    assert r["A"] < 1 < r["B"]

def test_did_recovers_effect():
    rng = np.random.default_rng(0)
    r = did_contrast(simulate_panel(rng, n_countries=300, effect=0.5, miss=0.0))
    assert abs(r["estimate"] - 0.5) < 0.1

def test_false_positive_rate_nominal():
    assert power(0.0, 60, reps=300, seed=3) < 0.09
