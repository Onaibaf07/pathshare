"""Registered models. All functions take tidy panels; tested on synthetic data only."""
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from scipy import stats

STAGES = {"authorship": 0, "patent": 1, "product": 2}

def h1_trend(df):
    """df: country, virus, stage (authorship|patent|product), y (transformed retention). Slope across stages."""
    d = df.assign(s=df["stage"].map(STAGES))
    m = smf.mixedlm("y ~ s + C(virus)", d, groups=d["country"]).fit(reml=False)
    return {"slope": m.params["s"], "se": m.bse["s"], "p": m.pvalues["s"], "n": len(d)}

def h2_income(df):
    """Adds low (1 = low or lower-middle income), rd, researchers. Test: stage x low interaction."""
    d = df.assign(s=df["stage"].map(STAGES))
    m = smf.mixedlm("y ~ s * low + rd + researchers + C(virus)", d, groups=d["country"]).fit(reml=False)
    return {"interaction": m.params["s:low"], "se": m.bse["s:low"], "p": m.pvalues["s:low"], "n": len(d)}

def h4a_event_study(panel, treated="influenza", t0=2011, window=5):
    """Country-level contrasts (treated minus control viruses) by event year, relative to t0-1.
    Returns estimates per lead/lag and a joint test of the leads (pre-trends)."""
    p = panel.dropna(subset=["y"]).copy(); p["tr"] = p["virus"] == treated
    m = p.groupby(["country", "year", "tr"])["y"].mean().unstack("tr").dropna()
    gap = (m[True] - m[False]).unstack("year")
    base = gap[t0 - 1]; out = {}
    for k in range(-window, window + 1):
        if k == -1 or t0 + k not in gap: continue
        d = (gap[t0 + k] - base).dropna()
        if len(d) > 2: out[k] = {"estimate": d.mean(), "se": d.std(ddof=1) / np.sqrt(len(d)), "n": len(d)}
    leads = [k for k in out if k < -1]
    chi = sum((out[k]["estimate"] / out[k]["se"]) ** 2 for k in leads)
    return {"by_year": out, "pretrend_p": float(stats.chi2.sf(chi, len(leads))) if leads else None}

def h3_speed(df):
    """df: country, year, domestic_share, median_days. Country and year fixed effects, clustered by country."""
    m = smf.ols("domestic_share ~ np.log1p(median_days) + C(country) + C(year)", df).fit(cov_type="cluster", cov_kwds={"groups": df["country"].astype("category").cat.codes})
    k = "np.log1p(median_days)"
    return {"coef": m.params[k], "se": m.bse[k], "p": m.pvalues[k], "n": int(m.nobs)}

def holm(pvals):
    """Holm step-down adjusted p values, in the input order."""
    order = np.argsort(pvals); adj = np.empty(len(pvals)); run = 0.0
    for i, idx in enumerate(order):
        run = max(run, (len(pvals) - i) * pvals[idx]); adj[idx] = min(1.0, run)
    return adj.tolist()

def h4b_staggered(panel, max_lead=3, max_lag=5, reps=300, seed=0):
    """Group-time average treatment effects for staggered adoption (Callaway and Sant'Anna, outcome regression
    without covariates). panel: country, year, y, g (first treated year; NaN = never treated).
    ATT(g,t) = mean change from g-1 to t in cohort g minus the same change in not-yet-treated and never-treated
    countries. Aggregated by event time; inference by country bootstrap."""
    w = panel.pivot_table(index="country", columns="year", values="y"); g = panel.groupby("country")["g"].first().reindex(w.index)
    def agg(w, g):
        ev = {}
        for gy in sorted(set(g.dropna().astype(int))):
            if gy - 1 not in w.columns: continue
            tr = w[g == gy]
            for t in w.columns:
                e = int(t - gy)
                if e == -1 or e < -max_lead or e > max_lag: continue
                ctl = w[g.isna() | (g > max(t, gy))]
                d1 = (tr[t] - tr[gy - 1]).dropna(); d0 = (ctl[t] - ctl[gy - 1]).dropna()
                if len(d1) and len(d0): ev.setdefault(e, []).append((d1.mean() - d0.mean(), len(d1)))
        by = {e: sum(a * n for a, n in v) / sum(n for _, n in v) for e, v in ev.items()}
        post = [by[e] for e in by if e >= 0]
        return by, (float(np.mean(post)) if post else np.nan)
    by, overall = agg(w, g); rng = np.random.default_rng(seed); boots = []
    for _ in range(reps):
        idx = rng.integers(0, len(w), len(w)); wb = w.iloc[idx].reset_index(drop=True); gb = g.iloc[idx].reset_index(drop=True)
        boots.append(agg(wb, gb)[1])
    se = float(np.nanstd(boots, ddof=1)); z = overall / se if se > 0 else np.nan
    return {"overall_att": overall, "se": se, "p": float(2 * stats.norm.sf(abs(z))), "by_event_time": by}

def h5_emergencies(df, events, window=2):
    """df: country, virus, year, ext_share (share of reuse papers with no author from the country of collection).
    events: {virus: declaration year}. Within-virus change from the pre window to the event window, compared with
    viruses not under an emergency in those years; one contrast per country, t test across countries."""
    rows = []
    for v, y0 in events.items():
        pre = df[(df.year >= y0 - window) & (df.year < y0)]; post = df[(df.year >= y0) & (df.year <= y0 + window)]
        other = [u for u in set(df.virus) if u != v and not (u in events and abs(events[u] - y0) <= window)]
        def chg(sel): return (post[sel(post)].groupby("country")["ext_share"].mean() - pre[sel(pre)].groupby("country")["ext_share"].mean())
        d = (chg(lambda x: x.virus == v) - chg(lambda x: x.virus.isin(other))).dropna()
        rows += [(c, v, val) for c, val in d.items()]
    c = pd.DataFrame(rows, columns=["country", "virus", "d"]).groupby("country")["d"].mean()
    t, p = stats.ttest_1samp(c, 0.0)
    return {"estimate": float(c.mean()), "se": float(c.std(ddof=1) / np.sqrt(len(c))), "p": float(p), "n_countries": len(c)}

def product_access(df):
    """df: country, days (first record to first vaccine delivery, or to freeze if censored), event (1 = delivered),
    quartile (0 = no data contributed, 1..4 = quartile of contribution), low (income). Cox model."""
    from lifelines import CoxPHFitter
    d = pd.get_dummies(df[["days", "event", "quartile", "low"]], columns=["quartile"], drop_first=True, dtype=float)
    m = CoxPHFitter().fit(d, "days", "event")
    return m.summary[["exp(coef)", "exp(coef) lower 95%", "exp(coef) upper 95%", "p"]].round(4).to_dict("index")
