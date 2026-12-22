"""Addendum 8, section 3: share-based measures and tests R1 to R3. Same definitions as exploratory.py (Addendum 7).
python analysis2.py --set=orig|rep [--links=B|confirmed]
The replication set (rep) is read only by this script and only after its commit."""
import sys, json, os, pickle, collections, numpy as np
sys.path.insert(0, '../reg'); sys.path.insert(0, '.')
import build, analysis as an, patents as pt, covariates as cv
from build import authors, sov
REP = ['wnv', 'rabies', 'hanta', 'rvf', 'jev', 'tbev', 'oropouche', 'cchf', 'hendra']
NBOOT, SEED = 2000, 20261222
def load_rep():
    V = {}
    for n in REP:
        r, A, B, o = build.load(f'data2/{n}'); V[n] = (an.eligible(r), A, B, o)
    return V
def load_orig():
    import run_analysis as ra
    return {n: v[:4] for n, v in ra.viruses().items()}
def links(v, mode, confirmed=None):
    r, A, B, o = v
    return B if mode == 'B' else {x for x in (A - B) if x in confirmed}
def patent_data(V, tag):
    f = f'pat_{tag}.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    pm = {p for v in V.values() for p, a in v[1] | v[2] if a in v[0] and p in v[3]}
    want = pt.openalex_ids(pm); cites, _ = pt.citations(want, 5); P = {c[1] for c in cites}; own = dict(pt.owners(P))
    py = {r['patent_id']: int(r['patent_date'][:4]) for r in pt.tsv('g_patent.tsv.zip') if r['patent_id'] in P}
    pickle.dump((cites, own, py), open(f, 'wb')); return cites, own, py
def grp(low): return lambda c: 'US' if c == 'US' else {1: 'L', 0: 'O'}.get(low.get(c), 'NA')
def boot(stat, units, rng):
    """units: dict country -> data. Percentile interval over resampled countries; two-sided p from the share at or below zero."""
    ks = sorted(units); est = stat([units[k] for k in ks]); d = []
    for _ in range(NBOOT):
        s = stat([units[ks[i]] for i in rng.integers(0, len(ks), len(ks))])
        if s is not None and s == s: d.append(s)
    d = np.array(d)
    return {'estimate': est, 'ci': [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))], 'p': float(min(1.0, 2 * max((d <= 0).mean(), 1 / (len(d) + 1)))), 'countries': len(ks)}
def totals(V, mode, cites, own, py, low, confirmed=None):
    """Cohorts released up to 2014. Records by country of collection; patents linked to those records through cited papers,
    granted within ten years; each patent has weight 1, split equally over its countries of collection."""
    G = grp(low); n = collections.Counter(); yr = collections.defaultdict(lambda: collections.defaultdict(set)); auth = collections.Counter(); npap = 0
    for v in V.values():
        recs, oa = v[0], v[3]; seen = set()
        for x in recs.values():
            if x['year'] <= 2014: n[x['iso']] += 1
        for p, a in links(v, mode, confirmed):
            x = recs.get(a)
            if not x or x['year'] > 2014: continue
            yr[p][x['iso']].add(x['year'])
            if oa.get(p, {}).get('year') and x['year'] - 1 <= oa[p]['year'] <= x['year'] + 5: seen.add(p)
        for p in seen:
            au = authors(oa, p, True)
            if au: npap += 1
            for z in au or []:
                for c in z['c']: auth[G(c)] += 1 / len(au) / len(z['c'])
    pc = collections.defaultdict(set); og = {}
    for p, pat, _ in cites:
        cs = [sov(o, True) for o in own.get(pat, []) if o]
        if not cs or not py.get(pat): continue
        for c, ys in yr.get(p, {}).items():
            if any(y <= py[pat] <= y + 10 for y in ys): pc[pat].add(c)
        og[pat] = collections.Counter(G(c) for c in cs); og[pat] = {k: x / len(cs) for k, x in og[pat].items()}
    U = {c: {'n': k, 'L': G(c) == 'L', 'w': 0.0, 'wl': 0.0} for c, k in n.items()}
    for pat, cs in pc.items():
        for c in cs: U[c]['w'] += 1 / len(cs); U[c]['wl'] += og[pat].get('L', 0) / len(cs)
    def stat(us):
        N = sum(u['n'] for u in us); W = sum(u['w'] for u in us)
        return None if not N or not W else sum(u['n'] for u in us if u['L']) / N - sum(u['wl'] for u in us) / W
    rec = collections.Counter(); pat_g = collections.Counter()
    for c, k in n.items(): rec[G(c)] += k
    for pat in pc:
        for k, x in og[pat].items(): pat_g[k] += x
    pct = lambda t: {k: round(100 * x / sum(t.values()), 2) for k, x in t.items()} if sum(t.values()) else {}
    out = {'records': sum(n.values()), 'papers': npap, 'patents': len(pc), 'records_pct': pct(rec), 'authorship_pct': pct(auth), 'patents_pct': pct(pat_g)}
    if len(pc) < 30 or len(U) < 10: out['R1'] = {'not_estimable': True, 'patents': len(pc), 'countries': len(U)}
    else: out['R1'] = boot(stat, U, np.random.default_rng(SEED))
    return out
def pairs(V, mode, cites, own, py, confirmed=None):
    ct = collections.defaultdict(set); oa = {}; U = set()
    for p, pat, _ in cites: ct[p].add(pat)
    for v in V.values():
        oa.update(v[3])
        for p, a in links(v, mode, confirmed):
            r = v[0].get(a)
            if r and p in ct: U.add((p, r['iso']))
    rows = []
    for p, c in U:
        au = authors(oa, p, True)
        if not au: continue
        d = sum(1 / len(x['c']) for x in au if c in x['c']) / len(au)
        for pat in ct[p]:
            cs = [sov(o, True) for o in own.get(pat, []) if o]
            if cs and py.get(pat): rows.append((c, p, pat, d, cs.count(c) / len(cs)))
    return rows
def pair_test(rows):
    if not rows: return {'not_estimable': True, 'pairs': 0}
    cl = collections.defaultdict(list)
    for x in rows: cl[x[0]].append(x)
    npat = len({x[2] for x in rows}); base = {'pairs': len(rows), 'papers': len({x[1] for x in rows}), 'patents': npat, 'countries': len(cl),
        'author_share': float(np.mean([x[3] for x in rows])), 'owner_share': float(np.mean([x[4] for x in rows]))}
    if len(cl) < 10 or npat < 30: return {**base, 'not_estimable': True}
    def mk(i): return lambda us: (lambda L: float(np.mean([x[i] for x in L])))([x for u in us for x in u])
    def diff(us):
        L = [x for u in us for x in u]; return float(np.mean([x[3] for x in L]) - np.mean([x[4] for x in L]))
    rng = np.random.default_rng(SEED); r = boot(diff, cl, rng)
    return {**base, **r, 'author_ci': boot(mk(3), cl, np.random.default_rng(SEED))['ci'], 'owner_ci': boot(mk(4), cl, np.random.default_rng(SEED))['ci']}
def holm(ps):
    o = np.argsort(ps); adj = np.empty(len(ps)); run = 0.0
    for i, k in enumerate(o): run = max(run, (len(ps) - i) * ps[k]); adj[k] = min(1.0, run)
    return adj.tolist()
def run(setname, mode='B'):
    V = load_rep() if setname == 'rep' else load_orig(); low = cv.wb()[0]
    confirmed = {tuple(x) for x in json.load(open('confirmed.json'))} if mode == 'confirmed' else None
    cites, own, py = patent_data(V, setname)
    OUT = {'set': setname, 'links': mode, 'by_virus': {n: {'eligible': len(v[0]), 'countries': len({x['iso'] for x in v[0].values()}),
           'linked_papers': len({p for p, a in links(v, mode, confirmed) if a in v[0]})} for n, v in V.items()}}
    OUT['totals'] = totals(V, mode, cites, own, py, low, confirmed); rows = pairs(V, mode, cites, own, py, confirmed)
    OUT['R2'] = pair_test([x for x in rows if low.get(x[0]) == 1]); OUT['R3'] = pair_test([x for x in rows if low.get(x[0]) == 0 and x[0] != 'US'])
    OUT['R1'] = OUT['totals'].pop('R1'); ps = [1.0 if t.get('not_estimable') else t['p'] for t in (OUT['R1'], OUT['R2'], OUT['R3'])]
    OUT['holm'] = dict(zip(('R1', 'R2', 'R3'), holm(ps)))
    OUT['replicated'] = {k: (not OUT[k].get('not_estimable')) and OUT['holm'][k] < 0.05 and OUT[k]['estimate'] > 0 for k in ('R1', 'R2', 'R3')}
    json.dump(OUT, open(f'results2_{setname}_{mode}.json', 'w'), indent=1); return OUT
if __name__ == '__main__':
    a = dict(x[2:].split('=') for x in sys.argv[1:] if x.startswith('--'))
    o = run(a.get('set', 'orig'), a.get('links', 'B')); print(json.dumps({k: o[k] for k in ('totals', 'R1', 'R2', 'R3', 'holm', 'replicated')}, indent=1))
