"""pathshare: retention ratio and pre-specified tests. Tested on synthetic data only."""
import numpy as np, pandas as pd
from scipy import stats

def retention_ratio(df):
    """df columns: country, virus, year, data_n, benefit_n (benefit held by the country of collection).
    Ratio = country share of benefit / country share of data, within virus-year."""
    g = df.groupby(["virus", "year"])
    out = df.copy()
    out["data_share"] = df["data_n"] / g["data_n"].transform("sum")
    out["benefit_share"] = df["benefit_n"] / g["benefit_n"].transform("sum")
    out["ratio"] = out["benefit_share"] / out["data_share"]
    return out

def did_contrast(panel, treated_virus="influenza", t0=2011, y="y"):
    """Country-level difference in differences: (treated post-pre) - (control post-pre).
    Inference by one-sample t test across countries (cluster = country)."""
    p = panel.dropna(subset=[y]).copy()
    p["post"] = p["year"] >= t0
    p["tr"] = p["virus"] == treated_virus
    m = p.groupby(["country", "tr", "post"])[y].mean().unstack(["tr", "post"])
    m = m.dropna()
    d = (m[(True, True)] - m[(True, False)]) - (m[(False, True)] - m[(False, False)])
    t, pval = stats.ttest_1samp(d, 0.0)
    return {"estimate": d.mean(), "se": d.std(ddof=1) / np.sqrt(len(d)), "p": pval, "n_countries": len(d)}

def simulate_panel(rng, n_countries=80, viruses=("influenza", "coronavirus", "flavivirus", "filovirus", "other"),
                   years=range(2000, 2020), effect=0.0, sd_cell=1.0, sd_country_virus=0.5, rho=0.4, miss=0.3):
    rows = []
    for c in range(n_countries):
        a_c = rng.normal(0, 1)
        for v in viruses:
            a_cv = rng.normal(0, sd_country_virus)
            e = 0.0
            for yr in years:
                e = rho * e + rng.normal(0, sd_cell * np.sqrt(1 - rho ** 2))
                yv = a_c + a_cv + 0.02 * (yr - 2000) + e
                if v == "influenza" and yr >= 2011:
                    yv += effect
                rows.append((c, v, yr, np.nan if rng.random() < miss else yv))
    return pd.DataFrame(rows, columns=["country", "virus", "year", "y"])

def power(effect, n_countries, reps=400, seed=1, **kw):
    rng = np.random.default_rng(seed)
    hits = 0
    for _ in range(reps):
        r = did_contrast(simulate_panel(rng, n_countries=n_countries, effect=effect, **kw))
        hits += r["p"] < 0.05
    return hits / reps
