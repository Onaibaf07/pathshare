"""Addendum 14: sensitivity of the descriptive product stage to sequencing shared through GISAID, using a published aggregate
(Brito et al. 2022, Nat. Commun. 13, 7003, Supplementary Data 1: percentage of COVID-19 cases sequenced per country and
epidemiological week, from GISAID metadata). No GISAID record is used."""
import sys, re, json, numpy as np, pandas as pd, pycountry
sys.path.insert(0, '../reg'); sys.path.insert(0, '.')
import product, covariates as cv
from models import product_access
F = 'gis/x/41467_2022_33713_MOESM4_ESM.xlsx'
def gisaid_indicator():
    t = pd.read_excel(F, sheet_name='Table S1', header=1)
    wk = [c for c in t.columns if (m := re.fullmatch(r'2020_EW(\d+)', str(c))) and 10 <= int(m.group(1)) <= 48]
    two = {x.alpha_3: x.alpha_2 for x in pycountry.countries}; out = {}
    for _, r in t.iterrows():
        c = two.get(str(r['Code']).strip())
        if not c: continue
        v = pd.to_numeric(r[wk], errors='coerce')
        out[c] = float(v.mean()) if v.notna().any() else 0.0
    return out, wk
def run():
    g, wk = gisaid_indicator(); base = product.run.__globals__
    # rebuild the product-stage table exactly as product.py does, then replace the contribution
    import glob, gzip, collections
    n = collections.Counter()
    for f in glob.glob('data/sars2/part*.gz'):
        for l in gzip.open(f, 'rt'):
            q = l.rstrip('\n').split('\t')
            if q[1][:10] <= '2020-11-30' and q[1][:4] >= '2019':
                c = product.build.sov(product.build.iso(q[3]))
                if c: n[c] += 1
    v = pd.read_csv('cov/owid_vax.csv', usecols=['iso_code', 'date', 'total_vaccinations']); end = pd.to_datetime(v.date).max(); t0 = pd.Timestamp('2020-12-02')
    two = {x.alpha_3: x.alpha_2 for x in pycountry.countries}; v['iso'] = v.iso_code.map(two); v = v.dropna(subset=['iso'])
    first = pd.to_datetime(v[v.total_vaccinations > 0].groupby('iso').date.min()); low, _, _, pop, _ = cv.wb(); rows = []
    for c in sorted(set(v.iso)):
        p = pop.get(c, {}).get(2020)
        if c not in low or not p: continue
        e = c in first.index
        rows.append({'country': c, 'days': max(1, ((first[c] if e else end) - t0).days), 'event': int(e), 'open_rate': n[c] / p * 1e6, 'gisaid': g.get(c), 'low': low[c]})
    d = pd.DataFrame(rows); OUT = {'weeks': [wk[0], wk[-1], len(wk)], 'countries_product_stage': len(d), 'countries_in_aggregate': int(d.gisaid.notna().sum())}
    d = d.dropna(subset=['gisaid']).copy()
    z = d.gisaid > 0; d['quartile'] = 0; d.loc[z, 'quartile'] = pd.qcut(d.gisaid[z], 4, labels=[1, 2, 3, 4]).astype(int)
    OUT['G_main'] = {'n': len(d), 'contributors': int(z.sum()), 'median_days_by_quartile': {int(k): float(x) for k, x in d.groupby('quartile').days.median().items()}, 'cox': product_access(d)}
    zo = d.open_rate > 0; d2 = d.copy(); d2['quartile'] = 0; d2.loc[zo, 'quartile'] = pd.qcut(d2.open_rate[zo], 4, labels=[1, 2, 3, 4]).astype(int)
    OUT['open_same_countries'] = {'n': len(d2), 'contributors': int(zo.sum()), 'cox': product_access(d2)}
    OUT['crosstab'] = {'open_and_gisaid': int((zo & z).sum()), 'gisaid_only': int((~zo & z).sum()), 'open_only': int((zo & ~z).sum()), 'neither': int((~zo & ~z).sum())}
    json.dump(OUT, open('results6_gisaid_sens.json', 'w'), indent=1); return OUT
if __name__ == '__main__': print(json.dumps(run(), indent=1))
