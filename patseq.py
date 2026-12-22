"""Addendum 8, section 4: patent-division nucleotide records (INSDC, through NCBI) for the 20 virus groups, and the
sequences of the eligible public records. Resumable. Output: pat/<group>.jsonl, seq/<group>.fna"""
import json, os, re, sys, time, glob, requests
S = requests.Session(); S.headers['User-Agent'] = 'pathshare/0.2 (academic study)'
E = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
# group -> (taxon for the patent-division query, data directories of the public records)
FLU = ['h3n8', 'h5n1', 'h5n2', 'h5n5', 'h5n6', 'h5n8', 'h7n2', 'h7n3', 'h7n4', 'h7n7', 'h7n9', 'h9n2', 'h10n3', 'h10n8']
G = {'influenza': (11320, [f'data/flu_{x}' for x in FLU]), 'dengue': (3052464, ['data/dengue']), 'zika': (64320, ['data/zika']),
     'yellow_fever': (3046277, ['data/yellow_fever']), 'ebola': (3044781, ['data/ebola']), 'marburg': (3044783, ['data/marburg']),
     'lassa': (3052310, ['data/lassa']), 'nipah': (3052225, ['data/nipah']), 'mpox': (10244, ['data/mpox']),
     'mers': (1335626, ['data/mers']), 'sarsr': (694009, ['data/sarsr']),
     'wnv': (3048448, ['data2/wnv']), 'rabies': (11292, ['data2/rabies']), 'hanta': (1980442, ['data2/hanta']), 'rvf': (3052676, ['data2/rvf']),
     'jev': (11072, ['data2/jev']), 'tbev': (11084, ['data2/tbev']), 'oropouche': (118655, ['data2/oropouche']),
     'cchf': (3052518, ['data2/cchf']), 'hendra': (3052223, ['data2/hendra'])}
def call(fn, **kw):
    for k in range(8):
        try:
            r = S.post(E + fn, data=kw, timeout=180)
            if r.status_code == 200 and 'error' not in r.text[:200].lower(): return r
        except Exception: pass
        time.sleep(min(60, 3 * 2 ** k))
    raise RuntimeError('eutils failed: ' + fn)
MON = dict(JAN=1, FEB=2, MAR=3, APR=4, MAY=5, JUN=6, JUL=7, AUG=8, SEP=9, OCT=10, NOV=11, DEC=12)
def parse(rec):
    m = re.search(r'^LOCUS +(\S+) +(\d+) bp', rec, re.M)
    if not m: return None
    j = re.search(r'JOURNAL +(Patent:.*?)(?=\n {0,3}\S|\nFEATURES|\nCOMMENT)', rec, re.S); t = re.search(r'TITLE +(.*?)(?=\n {2}JOURNAL)', rec, re.S)
    jt = re.sub(r'\s+', ' ', j.group(1)) if j else ''
    p = re.match(r'Patent: ([A-Z]{2}) (\S+?)-(\w+) (\d+) (\d\d)-(\w{3})-(\d{4});?\s*(.*)', jt)
    o = rec.find('\nORIGIN'); seq = re.sub(r'[^a-z]', '', rec[o + 7:]) if o >= 0 else ''
    d = {'acc': m.group(1), 'len': int(m.group(2)), 'title': re.sub(r'\s+', ' ', t.group(1)) if t else '', 'journal': jt, 'seq': seq}
    if p:
        app = p.group(8).strip().rstrip('.')
        d.update(office=p.group(1), number=p.group(2), kind=p.group(3), date=f'{p.group(7)}-{MON[p.group(6)]:02d}-{p.group(5)}', applicants=app,
                 owners=[(a.strip(' ,;'), c) for a, c in re.findall(r'([^\[\]]+?)\s*\[([A-Z]{2})\]', app)])
    return d
def patents(group):
    out = f'pat/{group}.jsonl'
    if os.path.exists(out): return
    r = call('esearch.fcgi', db='nuccore', term=f'txid{G[group][0]}[Organism:exp] AND gbdiv_pat[PROP]', retmode='json', usehistory='y').json()['esearchresult']
    n = int(r['count']); tmp = out + '.t'; k = 0
    with open(tmp, 'w') as f:
        for s in range(0, n, 200):
            t = call('efetch.fcgi', db='nuccore', query_key=r['querykey'], WebEnv=r['webenv'], retstart=s, retmax=200, rettype='gb', retmode='text').text
            for rec in t.split('\n//\n'):
                d = parse(rec)
                if d: f.write(json.dumps(d) + '\n'); k += 1
            time.sleep(.35)
    assert abs(k - n) <= max(2, n // 200), (group, k, n); os.rename(tmp, out); print('PAT', group, k, 'of', n, flush=True)
def sequences(group):
    out = f'seq/{group}.fna'
    if os.path.exists(out): return
    acc = []
    for d in G[group][1]:
        for l in open(f'{d}/records.jsonl'):
            x = json.loads(l)
            if x.get('country') or x.get('geo'): acc.append(x['acc'])
    acc = sorted(set(acc)); tmp = out + '.t'; done = set(); step = 20 if group == 'mpox' else 200
    if os.path.exists(tmp):
        for l in open(tmp):
            if l[0] == '>': done.add(l[1:].split('.')[0].split()[0])
    todo = [a for a in acc if a not in done]
    with open(tmp, 'a') as f:
        for i in range(0, len(todo), step):
            t = call('efetch.fcgi', db='nuccore', id=','.join(todo[i:i + step]), rettype='fasta', retmode='text').text
            f.write(t if t.endswith('\n') else t + '\n'); time.sleep(.35)
    got = sum(1 for l in open(tmp) if l[0] == '>'); print('SEQ', group, got, 'of', len(acc), flush=True)
    assert got >= 0.995 * len(acc), (group, got, len(acc)); os.rename(tmp, out)
if __name__ == '__main__':
    os.makedirs('pat', exist_ok=True); os.makedirs('seq', exist_ok=True)
    only = sys.argv[1:] or list(G)
    for g in only: patents(g)
    for g in only:
        if all(os.path.exists(f'{d}/records.jsonl') for d in G[g][1]): sequences(g)
        else: print('SEQ', g, 'waiting for records', flush=True)
    print('PATSEQ PASS DONE', flush=True)
