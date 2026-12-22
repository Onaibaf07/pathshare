"""Addendum 11: citations from European patents (Reliance on Science worldwide file) with owner countries from the European Publication Server."""
import sys, os, re, csv, json, time, collections, requests
sys.path.insert(0, '../reg'); sys.path.insert(0, '.')
import patents as pt, covariates as cv, analysis2 as A2
D = '../data/'; F = D + 'pcs_oa_world.csv'; URL = 'https://zenodo.org/records/7990690/files/_pcs_oa.csv?download=1'
EPS = 'https://data.epo.org/publication-server/rest/v1.2/patents/EP{n}NW{k}/document.xml'
def download():
    if os.path.exists(F): return
    with requests.get(URL, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(F + '.t', 'wb') as f:
            for b in r.iter_content(1 << 22): f.write(b)
    os.rename(F + '.t', F)
def ids(V):
    if os.path.exists('ep/want.json'): return json.load(open('ep/want.json'))
    pm = {p for v in V.values() for p, a in v[1] | v[2] if a in v[0] and p in v[3]}
    w = pt.openalex_ids(pm); json.dump(w, open('ep/want.json', 'w')); return w
def citations(want):
    if os.path.exists('ep/cites.json'): return json.load(open('ep/cites.json'))
    out = set()
    with open(F) as f:
        r = csv.DictReader(f); assert {'oaid', 'patent', 'confscore'} <= set(r.fieldnames), r.fieldnames
        for row in r:
            if row['patent'][:3].lower() == 'ep-' and row['oaid'] in want and int(row['confscore']) >= 5:
                p = row['patent'].lower().split('-'); out.add((want[row['oaid']], p[1], p[2].upper() if len(p) > 2 else 'A1'))
    out = sorted(out); json.dump(out, open('ep/cites.json', 'w')); return out
def fetch(n, k):
    """One document; the server answers 500 for a kind that does not exist, so a second 500 is taken as absent."""
    for t in range(2):
        try:
            r = requests.get(EPS.format(n=n, k=k), timeout=60)
            if r.status_code == 200: return r.text
            if r.status_code == 404: return None
        except requests.RequestException: pass
        time.sleep(2)
    return None
def parse(x, tag):
    cs = [(re.search(r'<ctry>([A-Z]{2})</ctry>', b) or [None, None])[1] for b in re.findall(rf'<{tag}>.*?</{tag}>', x, re.S)]
    d = re.search(r'<B140>\s*<date>(\d{4})', x); return [c for c in cs if c], (int(d.group(1)) if d else None)
def owner(n, kinds):
    """Granted patent (B1): proprietors and its publication year. Otherwise applicants of the application publications and the earliest year."""
    x = fetch(n, 'B1')
    if x:
        c, y = parse(x, 'B731')
        if not c: c, _ = parse(x, 'B711')
        return {'c': c, 'y': y, 'proprietor': True}
    c, ys = [], []
    for k in list(dict.fromkeys([k for k in kinds if k != 'B1'] + ['A1', 'A2'])):
        x = fetch(n, k)
        if x:
            ck, y = parse(x, 'B711'); c = c or ck
            if y: ys.append(y)
    return {'c': c, 'y': min(ys) if ys else None, 'proprietor': False}
def owners(cites):
    kinds = collections.defaultdict(set); O = {}
    for _, n, k in cites: kinds[n].add(k)
    if os.path.exists('ep/owners.json'): O = json.load(open('ep/owners.json'))
    for i, n in enumerate(sorted(kinds)):
        if n in O: continue
        O[n] = owner(n, sorted(kinds[n]))
        if len(O) % 25 == 0: json.dump(O, open('ep/owners.json', 'w')); print('EPS', len(O), 'of', len(kinds), flush=True)
    json.dump(O, open('ep/owners.json', 'w')); return O
def run():
    os.makedirs('ep', exist_ok=True); download(); low = cv.wb()[0]; VO, VR = A2.load_orig(), A2.load_rep()
    want = ids({**VO, **VR}); C = citations(want); O = owners(C)
    cites = [(p, n, '') for p, n, _ in C]; own = {n: o['c'] for n, o in O.items()}; py = {n: o['y'] for n, o in O.items() if o['y']}
    for name, V in (('orig', VO), ('rep', VR)):
        OUT = {'set': name, 'office': 'EP', 'citations_all': len(C), 'patents_all': len(O), 'patents_with_owner_country': sum(1 for o in O.values() if o['c']), 'patents_with_proprietor': sum(1 for o in O.values() if o['proprietor'])}
        OUT['totals'] = A2.totals(V, 'B', cites, own, py, low); rows = A2.pairs(V, 'B', cites, own, py)
        OUT['R2'] = A2.pair_test([x for x in rows if low.get(x[0]) == 1]); OUT['R3'] = A2.pair_test([x for x in rows if low.get(x[0]) == 0 and x[0] != 'US'])
        OUT['R1'] = OUT['totals'].pop('R1'); ps = [1.0 if t.get('not_estimable') else t['p'] for t in (OUT['R1'], OUT['R2'], OUT['R3'])]
        OUT['holm'] = dict(zip(('R1', 'R2', 'R3'), A2.holm(ps)))
        json.dump(OUT, open(f'results4_ep_{name}.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
if __name__ == '__main__': run()
