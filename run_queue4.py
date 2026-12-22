"""Addendum 8: replication viruses. Registered functions for records and route B (checkpointed); paged search; one logged
annotation pass; OpenAlex with retries. Resumable. Data in data2/<virus>/."""
import json, os, time, glob, requests, concurrent.futures as cf
import collect, linkb_ckpt, papers_small
Q = [('wnv', 3048448, '"West Nile"'), ('rabies', 11292, '(rabies OR lyssavirus)'),
     ('hanta', 1980442, '(hantavirus OR orthohantavirus OR Hantaan OR Puumala OR "Sin Nombre")'),
     ('rvf', 3052676, '"Rift Valley fever"'), ('jev', 11072, '"Japanese encephalitis"'),
     ('tbev', 11084, '"tick-borne encephalitis"'), ('oropouche', 118655, 'Oropouche'),
     ('cchf', 3052518, '"Crimean-Congo"'), ('hendra', 3052223, '"Hendra virus"')]
D = 'data2'
def log(*a):
    s = time.strftime('%F %T ') + ' '.join(map(str, a)); print(s, flush=True); open('execution4.log', 'a').write(s + '\n')
def total(t):
    for k in range(9):
        try: return requests.get(f'https://api.ncbi.nlm.nih.gov/datasets/v2/virus/taxon/{t}/dataset_report?page_size=1', timeout=60).json()['total_count']
        except Exception: time.sleep(10)
def stage_records():
    for name, tax, q in Q:
        d = f'{D}/{name}'; os.makedirs(d, exist_ok=True); r = f'{d}/records.jsonl'
        if os.path.exists(f'{d}/linksB.json') and os.path.exists(f'{d}/epmc_papers.json'): continue
        n = total(tax)
        for k in range(5):
            if os.path.exists(r) and sum(1 for _ in open(r)) == n: break
            try: collect.records(tax, r)
            except Exception as e: log('retry records', name, e); time.sleep(20)
        got = sum(1 for _ in open(r)); assert got == n, (name, got, n)
        if not os.path.exists(f'{d}/linksB.json'): linkb_ckpt.run(d)
        log('RECORDS+B', name, got, 'of', n)
        p = f'{d}/epmc_papers.json'
        if not os.path.exists(p):
            for k in range(40):
                try: v = papers_small.epmc_papers(f'{q} AND ACCESSION_TYPE:gen'); json.dump(v, open(p, 'w')); log('PAPERS', name, len(v)); break
                except Exception as e: log('search unavailable, retry', name); time.sleep(60)
def stage_annot():
    P = 'annot2.jsonl'; done = set()
    if os.path.exists(P):
        for l in open(P):
            try: done.add(json.loads(l)[0])
            except Exception: pass
    ids = set()
    for f in glob.glob(f'{D}/*/epmc_papers.json'): ids |= {f"{p['src']}:{p['id']}" for p in json.load(open(f))}
    todo = sorted(ids - done); S = requests.Session(); S.headers['User-Agent'] = 'pathshare/0.2 (academic study)'
    def one(ch):
        for k in range(8):
            try:
                r = S.get('https://www.ebi.ac.uk/europepmc/annotations_api/annotationsByArticleIds', params={'articleIds': ','.join(ch), 'type': 'Accession Numbers', 'format': 'JSON'}, timeout=90)
                if r.status_code == 200:
                    g = {}
                    for a in r.json(): g.setdefault(f"{a['source']}:{a['extId']}", set()).update((x.get('exact') or '').strip().split('.')[0].upper() for x in a.get('annotations', []))
                    return ch, g
            except Exception: pass
            time.sleep(min(60, 3 * 2 ** k))
        return ch, None
    f = open(P, 'a'); bad = 0
    with cf.ThreadPoolExecutor(6) as ex:
        B = [todo[i:i + 8] for i in range(0, len(todo), 8)]
        for j in range(0, len(B), 240):
            for ch, g in ex.map(one, B[j:j + 240]):
                if g is None: bad += 1; log('ANNOT FAILED', ch); continue
                for i in ch: f.write(json.dumps([i, sorted(g.get(i, []))]) + '\n')
            f.flush()
    log('ANNOT', len(ids), 'articles, failed batches', bad); assert not bad
def stage_links():
    ann = {}
    for l in open('annot2.jsonl'): i, a = json.loads(l); ann[i] = a
    OA = json.load(open('oa_all2.json')) if os.path.exists('oa_all2.json') else {}
    NEW = {}; todo = set()
    for name, _, _ in Q:
        d = f'{D}/{name}'; P = json.load(open(f'{d}/epmc_papers.json')); acc = {json.loads(l)['acc'] for l in open(f'{d}/records.jsonl')}
        A = sorted({(p['pmid'], a) for p in P if p.get('pmid') for a in ann[f"{p['src']}:{p['id']}"] if a in acc})
        B = [tuple(x) for x in json.load(open(f'{d}/linksB.json'))]; NEW[d] = (A, B); todo |= {p for p, _ in A} | {p for p, _ in B}
    need = sorted(todo - set(OA)); bad = 0
    for i in range(0, len(need), 50):
        for k in range(8):
            r = collect.get('https://api.openalex.org/works', params={'filter': 'pmid:' + '|'.join(need[i:i + 50]), 'per-page': 50, 'select': 'id,ids,publication_year,authorships'})
            if r is not None: break
            time.sleep(10)
        else: bad += 1; log('OPENALEX FAILED', i); continue
        for w in r.json()['results']:
            pm = ((w.get('ids') or {}).get('pmid') or '').rstrip('/').split('/')[-1]
            OA[pm] = {'year': w.get('publication_year'), 'authors': [{'pos': a.get('author_position'), 'countries': a.get('countries') or []} for a in w.get('authorships', [])]}
        time.sleep(.15)
        if i % 1000 == 0: json.dump(OA, open('oa_all2.json', 'w'))
    json.dump(OA, open('oa_all2.json', 'w')); assert not bad
    for d, (A, B) in NEW.items():
        ps = {p for p, _ in A} | {p for p, _ in B}; json.dump({p: OA[p] for p in ps if p in OA}, open(f'{d}/openalex.json', 'w'))
        json.dump({'A': A, 'B': B, 'A_nopmid': 0}, open(f'{d}/links.json', 'w'))
        log('LINKS', d, 'records', sum(1 for _ in open(f'{d}/records.jsonl')), 'A', len(A), 'B', len(B), 'papers', len(ps), 'not in OpenAlex', sum(p not in OA for p in ps))
if __name__ == '__main__':
    stage_records(); stage_annot(); stage_links(); log('QUEUE4 FINISHED')
