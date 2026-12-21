import json, math, collections, statistics as st, numpy as np
import pilot_analysis as P  # reuses mappings; prints summary once
from pathshare import did_contrast, simulate_panel
import pandas as pd
recs, oa, TERR = P.recs, P.oa, P.TERR
reuse = P.A - P.B
year = lambda r: int(r["release"][:4]) if r["release"] else None
# cell = country x cohort year; benefit = fractional authorship credit on reuse papers citing that cell's records
recn = collections.Counter(); credit = collections.Counter(); tot = collections.Counter()
for r in recs.values():
    if r["iso_sov"] and year(r): recn[(r["iso_sov"], year(r))] += 1
seen = set()
for p, a in reuse:
    r = recs[a]; y = year(r)
    if not r["iso_sov"] or not y or p not in oa: continue
    au = [x for x in oa[p]["authors"] if x["countries"]]
    if not au or (p, y) in seen: continue
    seen.add((p, y))
    for x in au:
        for k in {TERR.get(k, k) for k in x["countries"]}: credit[(k, y)] += 1 / len(au) / len(x["countries"]); tot[y] += 1 / len(au) / len(x["countries"])
rtot = collections.Counter()
for (c, y), n in recn.items(): rtot[y] += n
rows = []
for (c, y), n in recn.items():
    if n < 5 or tot[y] == 0: continue
    ratio = (credit[(c, y)] / tot[y]) / (n / rtot[y]); rows.append((c, y, math.asinh(ratio)))
df = pd.DataFrame(rows, columns=["country", "year", "y"])
g = df.groupby("country").filter(lambda d: len(d) >= 3)
within = (g["y"] - g.groupby("country")["y"].transform("mean"))
rho = []
for c, d in g.sort_values("year").groupby("country"):
    v = d["y"].values
    if len(v) >= 4 and np.std(v) > 0: rho.append(np.corrcoef(v[:-1], v[1:])[0, 1])
allc = len(set(df.country)); yrs = df.year.max() - df.year.min() + 1
out = {"cells": len(df), "countries": allc, "countries_ge3_cells": g.country.nunique(), "within_sd": round(float(within.std()), 2), "between_sd": round(float(g.groupby("country")["y"].mean().std()), 2),
       "median_lag1_corr": round(float(np.nanmedian(rho)), 2) if rho else None, "cell_fill": round(len(df) / (allc * yrs), 2), "zero_cells_pct": round(100 * float((df.y == 0).mean()), 1)}
print("CAL", json.dumps(out))
def power(effect, n, reps=300, seed=11):
    rng = np.random.default_rng(seed); h = 0
    for _ in range(reps):
        p = simulate_panel(rng, n_countries=n, effect=effect, sd_cell=out["within_sd"], sd_country_virus=out["between_sd"], rho=max(0.0, out["median_lag1_corr"] or 0.0), miss=min(0.9, 1 - out["cell_fill"]))
        try: h += did_contrast(p)["p"] < 0.05
        except Exception: pass
    return round(h / reps, 2)
res = {n: {e: power(e, n) for e in (0.25, 0.5, 0.75, 1.0)} for n in (40, 80, 120)}
print("POWER", json.dumps(res)); json.dump({"calibration": out, "power": res}, open("pilot/calibration.json", "w"), indent=1)
