"""Addendum 8, section 4: patents whose disclosed sequences match public records. python seqroute.py orig|rep"""
import sys, json, os, re, collections, numpy as np
sys.path.insert(0, '../reg'); sys.path.insert(0, '.')
import build, analysis as an, patents as pt, covariates as cv, patseq
from build import sov
from analysis2 import REP, boot, grp, SEED
ORIG = ['influenza', 'dengue', 'zika', 'yellow_fever', 'ebola', 'marburg', 'lassa', 'nipah', 'mpox', 'mers', 'sarsr']
SUF = r'\b(INC|INCORPORATED|LLC|LTD|LIMITED|GMBH|CO|CORP|CORPORATION|COMPANY|SA|AG|NV|BV|PLC|KK|SAS|SL|SRL|SPA|AB|AS|OY|THE)\b'
def norm(s): return re.sub(r'\s+', ' ', re.sub(SUF, ' ', re.sub(r'[^A-Z0-9 ]', ' ', s.upper()))).strip()
def records(g):
    R = {}
    for d in patseq.G[g][1]:
        r = build.load(d)[0]; R.update(an.eligible(r))
    return R
def run(setname):
    groups = REP if setname == 'rep' else ORIG; low = cv.wb()[0]; G = grp(low)
    P = {}; names = {}
    for g in patseq.G:                                   # applicant names with a country, from every group, for Japanese and Korean records
        if not os.path.exists(f'pat/{g}.jsonl'): continue
        for l in open(f'pat/{g}.jsonl'):
            x = json.loads(l)
            for nm, c in x.get('owners') or []: names.setdefault(norm(nm), collections.Counter())[c] += 1
    names = {k: v.most_common(1)[0][0] for k, v in names.items() if k}
    count = collections.Counter(); inv = {}; us = set()
    for g in groups:
        recs = records(g); pat = {}
        for l in open(f'pat/{g}.jsonl'):
            x = json.loads(l); count['patent sequences'] += 1
            if x.get('office') and len(x['seq']) >= 200: pat[x['acc']] = x; count['of 200 nt or more'] += 1
        best = {}
        for l in open(f'blast/{g}.tsv'):
            q, s, pid, ln, ql, bs = l.split('\t'); s = s.split('.')[0]; x = pat.get(q); r = recs.get(s)
            if not x or not r or float(pid) < 99 or int(ln) < 0.9 * int(ql) or not r['release'] or r['release'][:10] > x['date']: continue
            b = best.setdefault(q, [0.0, collections.Counter()]); bs = float(bs)
            if bs > b[0]: b[0] = bs; b[1] = collections.Counter()
            if bs == b[0]: b[1][r['iso']] += 1
        for q, (bs, cs) in best.items():
            x = pat[q]; count['matched sequences'] += 1; count['matched, office ' + x['office']] += 1
            first = (x.get('owners') or [[x['applicants'].split(',')[0].split('|')[0], None]])[0][0]
            k = (norm(x['title']), norm(first)); d = inv.setdefault(k, {'origin': [], 'owners': {}, 'offices': set(), 'groups': set(), 'us': set(), 'names': set()})
            d['origin'].append({c: 1 / len(cs) for c in cs}); d['offices'].add(x['office']); d['groups'].add(g)
            for nm, c in x.get('owners') or []: d['owners'][norm(nm)] = sov(c, True)
            if x['office'] == 'US': d['us'].add(re.sub(r'\D', '', x['number'])); us.add(re.sub(r'\D', '', x['number']))
            if x['office'] in ('JP', 'KR'):
                for nm in re.split(r'[,|]', x['applicants']):
                    if norm(nm): d['names'].add(norm(nm))
    own = pt.owners(us) if us else {}
    rows = []; og = collections.Counter(); wg = collections.Counter(); known = 0; by_office = collections.Counter()
    for k, d in inv.items():
        o = collections.Counter()
        for c in d['origin']:
            for cc, w in c.items(): o[cc] += w / len(d['origin'])
        ow = list(d['owners'].values())
        if not ow:
            for n in d['us']: ow += [sov(c, True) for c in own.get(n, []) if c]
        if not ow: ow = [sov(names[n], True) for n in d['names'] if n in names]
        for f in d['offices']: by_office[f] += 1
        for c, w in o.items(): og[G(c)] += w
        if not ow: continue
        known += 1
        for c in ow: wg[G(c)] += 1 / len(ow)
        for c, w in o.items(): rows.append((c, k, w, ow.count(c) / len(ow)))
    pct = lambda t: {a: round(100 * b / sum(t.values()), 2) for a, b in t.items()} if sum(t.values()) else {}
    def dom(sel):
        cl = collections.defaultdict(list)
        for r in rows:
            if sel(r[0]): cl[r[0]].append(r)
        if len(cl) < 10 or len({r[1] for c in cl.values() for r in c}) < 30: return {'not_estimable': True, 'countries': len(cl), 'patents': len({r[1] for c in cl.values() for r in c})}
        st = lambda us: (lambda L: sum(r[2] * r[3] for r in L) / sum(r[2] for r in L))([r for u in us for r in u])
        b = boot(st, cl, np.random.default_rng(SEED)); b.pop('p'); b['patents'] = len({r[1] for c in cl.values() for r in c}); return b
    OUT = {'set': setname, 'counts': dict(count), 'matched_patents': len(inv), 'owner_known': known, 'by_office': dict(by_office),
           'origin_pct': pct(og), 'owner_pct': pct(wg), 'domestic_ownership_L': dom(lambda c: low.get(c) == 1), 'domestic_ownership_O': dom(lambda c: low.get(c) == 0 and c != 'US')}
    json.dump(OUT, open(f'results2_seq_{setname}.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
if __name__ == '__main__': run(sys.argv[1])
