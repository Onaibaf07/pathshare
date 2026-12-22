"""Addendum 15: tests R2 and R3 with the cohort and follow-up rules that Addendum 8, section 3, states for R1 to R3.
analysis2.pairs() applied neither rule; analysis2.totals() (R1 and the totals) did and is not changed.
python analysis3.py   -> results7_pairs.json (six settings: United States and European patents)
Reads only files already collected (pat_orig.pkl, pat_rep.pkl, confirmed.json, ep/cites.json, ep/owners.json)."""
import sys, json, pickle, collections, numpy as np
sys.path.insert(0, '../reg'); sys.path.insert(0, '.')
import analysis2 as A2, covariates as cv
from build import authors, sov
LAST, FU = 2014, 10
def pairs(V, mode, cites, own, py, confirmed=None, paper_window=False):
    """One row per country of collection, paper and patent. A row needs a record of that country linked to the paper and
    released up to 2014, and a patent granted from the release year of such a record to ten years after it: the rule that
    totals() applies to patents. paper_window=True also requires the paper to be published from one year before to five
    years after the release of such a record (the rule of the authorship totals)."""
    ct = collections.defaultdict(set); oa = {}; yr = collections.defaultdict(lambda: collections.defaultdict(set))
    for p, pat, _ in cites: ct[p].add(pat)
    for v in V.values():
        recs = v[0]; oa.update(v[3])
        for p, a in A2.links(v, mode, confirmed):
            x = recs.get(a)
            if not x or x['year'] > LAST or p not in ct: continue
            if paper_window and not (v[3].get(p, {}).get('year') and x['year'] - 1 <= v[3][p]['year'] <= x['year'] + 5): continue
            yr[p][x['iso']].add(x['year'])
    rows = []
    for p in sorted(yr):
        au = authors(oa, p, True)
        if not au: continue
        for c in sorted(yr[p]):
            d = sum(1 / len(x['c']) for x in au if c in x['c']) / len(au)
            for pat in sorted(ct[p]):
                cs = [sov(o, True) for o in own.get(pat, []) if o]
                if not cs or not py.get(pat): continue
                if not any(y <= py[pat] <= y + FU for y in yr[p][c]): continue
                rows.append((c, p, pat, d, cs.count(c) / len(cs)))
    return rows
def collapse(rows):
    """One row per country of collection and patent: authorship averaged over the cited papers of that country."""
    g = collections.defaultdict(list)
    for c, p, pat, d, o in rows: g[c, pat].append((d, o))
    return [(c, 'papers', pat, float(np.mean([x[0] for x in L])), L[0][1]) for (c, pat), L in sorted(g.items())]
def tests(rows, low):
    L = [x for x in rows if low.get(x[0]) == 1]; O = [x for x in rows if low.get(x[0]) == 0 and x[0] != 'US']
    return A2.pair_test(L), A2.pair_test(O)
def setting(V, mode, cites, own, py, low, confirmed=None):
    T = A2.totals(V, mode, cites, own, py, low, confirmed); R1 = T.pop('R1'); out = {'totals': T, 'R1': R1}
    rows = pairs(V, mode, cites, own, py, confirmed); out['patents_in_all_rows'] = len({x[2] for x in rows})
    out['R2'], out['R3'] = tests(rows, low)
    ps = [1.0 if t.get('not_estimable') else t['p'] for t in (out['R1'], out['R2'], out['R3'])]
    out['holm'] = dict(zip(('R1', 'R2', 'R3'), A2.holm(ps)))
    out['replicated'] = {k: (not out[k].get('not_estimable')) and out['holm'][k] < 0.05 and out[k]['estimate'] > 0 for k in ('R1', 'R2', 'R3')}
    s = {}
    s['R2_one_row_per_patent'], s['R3_one_row_per_patent'] = tests(collapse(rows), low)
    s['R2_paper_window'], s['R3_paper_window'] = tests(pairs(V, mode, cites, own, py, confirmed, paper_window=True), low)
    out['sensitivity'] = s; return out
def run():
    low = cv.wb()[0]; VO, VR = A2.load_orig(), A2.load_rep(); conf = {tuple(x) for x in json.load(open('confirmed.json'))}; OUT = {}
    for name, V in (('orig', VO), ('rep', VR)):
        cites, own, py = pickle.load(open(f'pat_{name}.pkl', 'rb'))
        OUT[f'us_{name}_B'] = setting(V, 'B', cites, own, py, low)
        OUT[f'us_{name}_confirmed'] = setting(V, 'confirmed', cites, own, py, low, conf)
    C = json.load(open('ep/cites.json')); O = json.load(open('ep/owners.json'))
    cites = [(p, n, '') for p, n, _ in C]; own = {n: o['c'] for n, o in O.items()}; py = {n: o['y'] for n, o in O.items() if o['y']}
    for name, V in (('orig', VO), ('rep', VR)): OUT[f'ep_{name}_B'] = setting(V, 'B', cites, own, py, low)
    json.dump(OUT, open('results7_pairs.json', 'w'), indent=1); return OUT
if __name__ == '__main__':
    o = run()
    for k, v in o.items():
        print(k, json.dumps({'patents_totals': v['totals']['patents'], 'patents_in_all_rows': v['patents_in_all_rows'], 'R1': v['R1'], 'R2': v['R2'], 'R3': v['R3'], 'holm': v['holm'], 'replicated': v['replicated'], 'sensitivity': v['sensitivity']}))
