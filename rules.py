"""Addendum 8, section 6: tests of rules on pairs of a paper and a country of collection (first publication), all 20 virus groups."""
import sys, json, collections, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, '../reg'); sys.path.insert(0, '.')
import build, covariates as cv
from build import authors
from models import h4b_staggered
from analysis2 import load_rep, load_orig
def units():
    rows = []
    for V in (load_orig(), load_rep()):
        for n, (recs, A, B, oa) in V.items():
            u = {}
            for p, a in B:
                r = recs.get(a); py = oa.get(p, {}).get('year')
                if not r or not py or r['year'] > 2020 or not (r['year'] - 1 <= py <= r['year'] + 5): continue
                u[p, r['iso']] = min(u.get((p, r['iso']), 9999), r['year'])
            for (p, c), y in u.items():
                au = authors(oa, p, True)
                if au: rows.append({'paper': p, 'country': c, 'virus': n, 'year': y, 'y': float(any(c in x['c'] for x in au))})
    return pd.DataFrame(rows)
def reading(est, lo, hi): return 'effect' if lo > 0 or hi < 0 else ('larger than 10 points ruled out' if lo > -0.10 and hi < 0.10 else 'inconclusive')
def h4a(d):
    d = d.assign(flu=(d.virus == 'influenza').astype(int)); d['post'] = d.flu * (d.year >= 2011); cl = d.country.astype('category').cat.codes
    for k in range(2006, 2011): d[f'lead{k}'] = d.flu * (d.year == k)
    def fit(extra): return smf.ols('y ~ post + C(country) + C(virus) + C(year)' + extra, d).fit(cov_type='cluster', cov_kwds={'groups': cl})
    m = fit(''); ev = fit(' + ' + ' + '.join(f'lead{k}' for k in range(2006, 2011)))
    pre = float(ev.wald_test(', '.join(f'lead{k} = 0' for k in range(2006, 2011)), scalar=True).pvalue)
    d['trend'] = d.flu * (d.year - 2011); t = fit(' + trend')
    def res(m): lo, hi = m.conf_int().loc['post']; return {'estimate': float(m.params['post']), 'se': float(m.bse['post']), 'ci': [float(lo), float(hi)], 'p': float(m.pvalues['post']), 'reading': reading(m.params['post'], lo, hi)}
    out = {'main': res(m), 'pretrend_p': pre, 'leads': {k: [float(ev.params[f'lead{k}']), float(ev.bse[f'lead{k}'])] for k in range(2006, 2011)}, 'with_influenza_trend': res(t),
           'units': len(d), 'countries': int(d.country.nunique()), 'influenza_units': int(d.flu.sum()), 'influenza_countries': int(d[d.flu == 1].country.nunique())}
    a, b = out['main'], out['with_influenza_trend']
    out['conclusion'] = a['reading'] if pre >= 0.10 or a['reading'] == b['reading'] else 'inconclusive'
    return out
def h4b(d):
    nag, _ = cv.nagoya(); p = d.groupby(['country', 'year'], as_index=False).y.mean(); p = p[p.year >= 2005]
    p['g'] = p.country.map(lambda c: float(nag[c][:4]) if c in nag else np.nan); r = h4b_staggered(p)
    lo, hi = r['overall_att'] - 1.96 * r['se'], r['overall_att'] + 1.96 * r['se']
    return {**{k: (v if not isinstance(v, dict) else {str(a): float(b) for a, b in v.items()}) for k, v in r.items()}, 'ci': [lo, hi], 'reading': reading(r['overall_att'], lo, hi),
            'country_years': len(p), 'countries': int(p.country.nunique()), 'treated_countries': int(p.dropna(subset=['g']).country.nunique())}
if __name__ == '__main__':
    d = units(); out = {'H4a_prime': h4a(d), 'H4b_prime': h4b(d)}
    json.dump(out, open('results2_rules.json', 'w'), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
