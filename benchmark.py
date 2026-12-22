"""Addendum 9, section C1, with the control set of Addendum 10: benchmark of sequence papers against other virology papers.
Unit: a citation from a US patent to a paper, for each country with authors on the paper. Outcome: that country's share of patent ownership."""
import sys, os, json, time, pickle, collections, requests, numpy as np
sys.path.insert(0, '../reg'); sys.path.insert(0, '.')
import patents as pt, covariates as cv
from build import sov
from analysis2 import load_rep, load_orig, grp
NBOOT, SEED, Y0, Y1 = 2000, 20261222, 1995, 2014
API = 'https://api.openalex.org/'
def get(path, params):
    for k in range(8):
        try:
            r = requests.get(API + path, params=params, timeout=90)
            if r.status_code == 200: return r.json()
        except requests.RequestException: pass
        time.sleep(3 + 3 * k)
    raise RuntimeError('OpenAlex request failed: ' + path)
JOURNALS = ('J Virol', 'Virology', 'J Gen Virol', 'Arch Virol', 'Virus Res', 'J Med Virol')
QUERY = '(' + ' OR '.join(f'JOURNAL:"{j}"' for j in JOURNALS) + f') AND PUB_YEAR:[{Y0} TO {Y1}] AND SRC:MED'
def fetch_control():
    """Addendum 10: articles of six virology journals, 1995 to 2014, from Europe PMC; author countries from OpenAlex by PMID (first page only). Resumable."""
    import papers_small
    os.makedirs('bench', exist_ok=True)
    if not os.path.exists('bench/epmc.json'): json.dump(sorted({p['pmid'] for p in papers_small.epmc_papers(QUERY) if p['pmid']}), open('bench/epmc.json', 'w'))
    pm = json.load(open('bench/epmc.json')); done = set()
    if os.path.exists('bench/works_epmc.jsonl'): done = {json.loads(l)['q'] for l in open('bench/works_epmc.jsonl')}
    todo = [p for p in pm if p not in done]
    with open('bench/works_epmc.jsonl', 'a') as f:
        for i in range(0, len(todo), 50):
            b = todo[i:i + 50]; j = get('works', {'filter': 'pmid:' + '|'.join(b), 'per-page': 50, 'select': 'id,ids,publication_year,authorships'}); got = {}
            for w in j['results']:
                got[((w.get('ids') or {}).get('pmid') or '').rstrip('/').split('/')[-1]] = {'w': w['id'].split('/')[-1].lstrip('W'), 'y': w.get('publication_year'), 'au': [sorted(set(a.get('countries') or [])) for a in w.get('authorships') or []]}
            for p in b: f.write(json.dumps({'q': p, 'pmid': p, **got.get(p, {'w': None, 'y': None, 'au': []})}) + '\n')
            f.flush()
            if (i // 50) % 100 == 0: print('control lookups', i + len(b), 'of', len(todo), flush=True)
def shares(au):
    """Fractional authorship by country: authors with a country only, as in build.authors."""
    au = [{sov(k, True) for k in a} for a in au if a]; s = collections.Counter()
    for a in au:
        for c in a: s[c] += 1 / len(au) / len(a)
    return s
def units():
    V = {**load_orig(), **load_rep()}; linked = {p for v in V.values() for p, a in v[1] | v[2]}
    seq = {}
    for v in V.values():
        for p, a in v[2]:
            y = v[3].get(p, {}).get('year')
            if a in v[0] and y and Y0 <= y <= Y1: seq[p] = (y, shares([x['countries'] for x in v[3][p].get('authors', [])]))
    cites = []; own = {}; py = {}
    for tag in ('orig', 'rep'):
        c, o, y = pickle.load(open(f'pat_{tag}.pkl', 'rb')); cites += [(p, pat) for p, pat, _ in c if p in seq]; own.update(o); py.update(y)
    ctrl = {}; seen = set(); J = set(json.load(open('bench/epmc.json')))
    for l in open('bench/works_epmc.jsonl'):
        w = json.loads(l)
        if not w['w'] or w['w'] in seen or w['pmid'] in linked or not w['y'] or not (Y0 <= w['y'] <= Y1): continue
        seen.add(w['w']); s = shares(w['au'])
        if s: ctrl[w['w']] = (w['y'], s)
    cc, _ = pt.citations({k: k for k in ctrl}, 5); cc = [(p, pat) for p, pat, _ in cc]; P = {pat for _, pat in cc} - set(own)
    own.update(dict(pt.owners(P))); py.update({r['patent_id']: int(r['patent_date'][:4]) for r in pt.tsv('g_patent.tsv.zip') if r['patent_id'] in P})
    rows = []; pats = {0: {}, 1: {}}
    for arm, C, src in ((1, set(cites), seq), (0, set(cc), ctrl)):
        for p, pat in C:
            y, s = src[p]; cs = [sov(o, True) for o in own.get(pat, []) if o]
            if not cs or not py.get(pat) or not (y <= py[pat] <= y + 10): continue
            pats[arm][pat] = cs
            for c, a in s.items(): rows.append((c, arm, (y - Y0) // 5, a, cs.count(c) / len(cs), pat, arm == 0 or p in J))
    return rows, pats, len(seq), len(ctrl), len(seq.keys() & J)
def test(rows):
    """Sequence minus control in mean ownership share; control weighted to the sequence units over year bin and authorship third."""
    S = [r for r in rows if r[1] == 1]; C = [r for r in rows if r[1] == 0]
    base = {'sequence_units': len(S), 'control_units': len(C), 'countries_sequence': len({r[0] for r in S}), 'countries_control': len({r[0] for r in C}),
            'patents_sequence': len({r[5] for r in S}), 'patents_control': len({r[5] for r in C})}
    if min(base['countries_sequence'], base['countries_control']) < 10 or min(base['patents_sequence'], base['patents_control']) < 30: return {**base, 'not_estimable': True}
    q = np.quantile([r[3] for r in S], [1 / 3, 2 / 3]); cell = lambda r: (r[2], int(np.searchsorted(q, r[3], side='right')))
    cl = collections.defaultdict(list)
    for r in rows: cl[r[0]].append((r[1], cell(r), r[4]))
    def stat(us, parts=False):
        L = [x for u in us for x in u]; ns = collections.Counter(x[1] for x in L if x[0] == 1); nc = collections.Counter(x[1] for x in L if x[0] == 0)
        ok = {k for k in ns if nc.get(k)}; n = sum(ns[k] for k in ok)
        if not n: return None
        ms = sum(x[2] for x in L if x[0] == 1 and x[1] in ok) / n; mc = sum(x[2] * ns[x[1]] / nc[x[1]] for x in L if x[0] == 0 and x[1] in ok) / n
        return (ms, mc, n, sum(ns.values())) if parts else ms - mc
    ks = sorted(cl); full = stat([cl[k] for k in ks], True)
    if full is None: return {**base, 'not_estimable': True, 'reason': 'no cell with units in both arms'}
    ms, mc, n, nall = full; rng = np.random.default_rng(SEED); d = []
    for _ in range(NBOOT):
        s = stat([cl[ks[i]] for i in rng.integers(0, len(ks), len(ks))])
        if s is not None: d.append(s)
    d = np.array(d); lo, hi = float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))
    return {**base, 'sequence_mean': ms, 'control_weighted_mean': mc, 'estimate': ms - mc, 'ci': [lo, hi], 'p': float(min(1.0, 2 * max(min((d <= 0).mean(), (d >= 0).mean()), 1 / (len(d) + 1)))),
            'sequence_units_with_support': n, 'sequence_units_all': nall, 'authorship_third_cutpoints': [float(x) for x in q],
            'mean_authorship_sequence': float(np.mean([r[3] for r in S])), 'mean_authorship_control': float(np.mean([r[3] for r in C])),
            'control_unweighted_mean': float(np.mean([r[4] for r in C])), 'reading': 'additional gap' if hi < 0 else ('advantage' if lo > 0 else 'no evidence of a difference')}
def run():
    fetch_control(); low = cv.wb()[0]; G = grp(low); rows, pats, nseq, nctrl, nseqj = units()
    def own_pct(P):
        t = collections.Counter()
        for cs in P.values():
            for c in cs: t[G(c)] += 1 / len(cs)
        return {k: round(100 * x / sum(t.values()), 2) for k, x in t.items()} if t else {}
    OUT = {'sequence_papers': nseq, 'sequence_papers_in_the_six_journals': nseqj, 'control_papers': nctrl, 'patents_sequence': len(pats[1]), 'patents_control': len(pats[0]),
           'ownership_pct_sequence': own_pct(pats[1]), 'ownership_pct_control': own_pct(pats[0]),
           'B1': test([r for r in rows if G(r[0]) == 'L']), 'B2': test([r for r in rows if G(r[0]) == 'O']),
           'B1_same_journals': test([r for r in rows if G(r[0]) == 'L' and r[6]]), 'B2_same_journals': test([r for r in rows if G(r[0]) == 'O' and r[6]])}
    json.dump(OUT, open('results3_benchmark.json', 'w'), indent=1); return OUT
if __name__ == '__main__': print(json.dumps(run(), indent=1))
