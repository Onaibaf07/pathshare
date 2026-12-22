"""Addendum 8, section 5: classification of all text-mined links that are not in the reference fields.
python classify.py fetch   -> allpass.jsonl (window of text around each accession, from PubMed Central; not redistributed)
python classify.py train   -> classifier_cv.json (cross-validated precision and recall by threshold; the threshold rule)
python classify.py predict -> confirmed.json (links above the threshold), classifier_summary.json"""
import sys, json, os, re, time, collections, numpy as np, requests
sys.path.insert(0, '../reg'); sys.path.insert(0, '.')
ACC = re.compile(r'\b[A-Z]{1,2}_?\d{5,8}\b')
def window(t, acc):
    j = t.find(acc)
    if j < 0: return None
    return ACC.sub('ACCX', t[max(0, j - 150):j]) + ' ACCTARGET ' + ACC.sub('ACCX', t[j + len(acc):j + len(acc) + 90])
def fetch():
    from analysis2 import load_rep, load_orig
    import passages_pmc
    m = json.load(open('pmcmap.json')); want = collections.defaultdict(list)
    for tag, V in (('orig', load_orig()), ('rep', load_rep())):
        for n, (recs, A, B, oa) in V.items():
            for p, a in sorted(A - B):
                if a in recs: want[p].append((tag, n, a))
    done = set()
    if os.path.exists('allpass.jsonl'):
        for l in open('allpass.jsonl'): done.add(json.loads(l)['pmid'])
    todo = [p for p in sorted(want) if p not in done]; f = open('allpass.jsonl', 'a'); print('papers', len(want), 'to fetch', len(todo), flush=True)
    for i in range(0, len(todo), 20):
        b = todo[i:i + 20]; T = passages_pmc.fetch([m[p] for p in b if p in m]) if any(p in m for p in b) else {}
        for p in b:
            t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', T.get(p, '')))
            f.write(json.dumps({'pmid': p, 'pmc': p in m, 'text': bool(t), 'links': [[tag, n, a, window(t, a)] for tag, n, a in want[p]]}) + '\n')
        f.flush(); time.sleep(.4)
    print('FETCH DONE', flush=True)
def training():
    L = [json.loads(l) for l in open('passages.jsonl')]; s = ''.join(open('labels1.txt').read().split()); o = json.load(open('orders.json'))['o1']
    lab = {i: s[n] for n, i in enumerate(o)}
    X = [window(x['passage'], x['acc']) for x in L]; y = np.array([lab[i] == 'R' for i in range(len(L))])
    return X, y
def model():
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, lowercase=True), LogisticRegression(C=4.0, max_iter=2000, class_weight='balanced'))
def train():
    from sklearn.model_selection import StratifiedKFold, cross_val_predict
    X, y = training(); p = cross_val_predict(model(), X, y, cv=StratifiedKFold(5, shuffle=True, random_state=20261222), method='predict_proba')[:, 1]
    grid = {}
    for t in np.arange(0.50, 0.995, 0.01):
        k = p >= t
        if k.sum(): grid[round(float(t), 2)] = {'n': int(k.sum()), 'precision': float(y[k].mean()), 'recall': float(y[k].sum() / y.sum())}
    ok = [t for t, g in grid.items() if g['precision'] >= 0.90]; tau = min(ok) if ok else None
    out = {'n': len(y), 'reuse_labels': int(y.sum()), 'threshold': tau, 'at_threshold': grid.get(tau), 'usable': bool(tau is not None and grid[tau]['recall'] >= 0.30), 'grid': grid}
    json.dump(out, open('classifier_cv.json', 'w'), indent=1); print(json.dumps({k: v for k, v in out.items() if k != 'grid'}, indent=1))
def predict():
    cvr = json.load(open('classifier_cv.json')); assert cvr['usable'], 'classifier below the registered bar: analysis dropped'
    X, y = training(); m = model().fit(X, y); rows = []
    for l in open('allpass.jsonl'):
        x = json.loads(l)
        for tag, n, a, w in x['links']: rows.append((tag, n, x['pmid'], a, w))
    have = [r for r in rows if r[4]]; pr = m.predict_proba([r[4] for r in have])[:, 1]; conf = [(r[2], r[3]) for r, q in zip(have, pr) if q >= cvr['threshold']]
    S = {}
    for tag in ('orig', 'rep'):
        a = [r for r in rows if r[0] == tag]; h = [(r, q) for r, q in zip(have, pr) if r[0] == tag]
        S[tag] = {'links': len(a), 'with_text': len(h), 'confirmed_reuse': int(sum(q >= cvr['threshold'] for _, q in h)), 'papers_confirmed': len({r[2] for r, q in h if q >= cvr['threshold']})}
    json.dump(conf, open('confirmed.json', 'w')); json.dump(S, open('classifier_summary.json', 'w'), indent=1); print(S)
if __name__ == '__main__': {'fetch': fetch, 'train': train, 'predict': predict}[sys.argv[1]]()
