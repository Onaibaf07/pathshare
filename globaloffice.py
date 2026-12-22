"""Addendum 12: where patents citing first-publication papers are filed, all offices of the Reliance on Science worldwide file."""
import sys, os, csv, json, collections, numpy as np
sys.path.insert(0, '../reg'); sys.path.insert(0, '.')
import covariates as cv, analysis2 as A2
from build import sov
F = '../data/pcs_oa_world.csv'; REGIONAL = {'EP', 'WO', 'EA', 'AP', 'OA', 'GC'}; NBOOT, SEED = 2000, 20261222
def citations(want):
    if os.path.exists('ep/cites_all.json'): return json.load(open('ep/cites_all.json'))
    out = set(); offices = collections.Counter()
    with open(F) as f:
        r = csv.DictReader(f)
        for row in r:
            p = row['patent'].lower().split('-'); offices[p[0].upper()] += 1
            if row['oaid'] in want and int(row['confscore']) >= 5 and len(p) > 1: out.add((want[row['oaid']], p[0].upper(), p[1]))
    out = sorted(out); json.dump(out, open('ep/cites_all.json', 'w')); json.dump(offices, open('ep/offices_in_file.json', 'w')); return out
def run():
    want = json.load(open('ep/want.json')); C = citations(want); low = cv.wb()[0]; G = A2.grp(low)
    allof = json.load(open('ep/offices_in_file.json'))
    def og(o): return 'US' if o == 'US' else 'regional' if o in REGIONAL else {'L': 'national, group L', 'O': 'national, other', 'NA': 'national, unclassified'}[G(sov(o, True))]
    lfile = sorted(o for o in allof if og(o) == 'national, group L')
    bp = collections.defaultdict(set)
    for p, o, n in C: bp[p].add((o, n))
    for name, V in (('orig', A2.load_orig()), ('rep', A2.load_rep())):
        pc = collections.defaultdict(set)
        for v in V.values():
            for p, a in v[2]:
                x = v[0].get(a)
                if x and x['year'] <= 2014 and p in bp: pc[p].add(x['iso'])
        docs = {d for p in pc for d in bp[p]}; off = collections.Counter(o for o, _ in docs); grp = collections.Counter(og(o) for o, _ in docs)
        pct = lambda t: {k: round(100 * v / sum(t.values()), 2) for k, v in t.most_common()} if t else {}
        OUT = {'set': name, 'papers_cited': len(pc), 'documents': len(docs), 'by_office_n': dict(off.most_common()), 'by_office_pct': pct(off), 'by_office_group_pct': pct(grp),
               'offices_in_file': len(allof), 'group_L_national_offices_in_file': {o: allof[o] for o in lfile}}
        for g in ('L', 'O'):
            cl = collections.defaultdict(list)
            for p, cs in pc.items():
                for c in cs:
                    if G(c) == g:
                        for o, n in bp[p]: cl[c].append(float(sov(o, True) == c and o not in REGIONAL))
            nd = len({d for p, cs in pc.items() if any(G(c) == g for c in cs) for d in bp[p]})
            base = {'pairs': sum(map(len, cl.values())), 'countries': len(cl), 'documents': nd}
            if len(cl) < 10 or nd < 30: OUT['G2_' + g] = {**base, 'not_estimable': True}; continue
            ks = sorted(cl); st = lambda us: float(np.mean([x for u in us for x in u])); rng = np.random.default_rng(SEED)
            d = [st([cl[ks[i]] for i in rng.integers(0, len(ks), len(ks))]) for _ in range(NBOOT)]
            OUT['G2_' + g] = {**base, 'home_office_share': st([cl[k] for k in ks]), 'ci': [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                              'countries_with_any_home_filing': sum(1 for k in ks if any(cl[k]))}
        json.dump(OUT, open(f'results5_global_{name}.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
if __name__ == '__main__': run()
