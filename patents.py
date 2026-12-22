"""Addendum v1.1: patent stage. Written and tested on the pilot virus only, before any confirmatory patent analysis.
Front-page or in-text citations from US patents to linked papers (Reliance on Science), assignee country from PatentsView."""
import csv, io, json, zipfile, collections, math, sys, re, time, requests
sys.path.insert(0,'../reg')
from build import load, sov
D='../data/'
def pid(s):  # 'us-10494607-b2' -> '10494607'
    p=s.lower().split('-'); return p[1].upper() if len(p)>1 and p[0]=='us' else None
def openalex_ids(pmids):
    ids={}; pm=sorted(pmids)
    for i in range(0,len(pm),50):
        for k in range(5):
            r=requests.get('https://api.openalex.org/works',params={'filter':'pmid:'+'|'.join(pm[i:i+50]),'per-page':50,'select':'id,ids'},timeout=60)
            if r.status_code==200: break
            time.sleep(2+2*k)
        r.raise_for_status()
        for w in r.json()['results']: ids[w['id'].split('/')[-1].lstrip('W')]=((w.get('ids') or {}).get('pmid') or '').rstrip('/').split('/')[-1]
    return ids
def citations(want, minconf):
    out=[]; dist=collections.Counter()
    with open(D+'pcs_oa_uspto.csv') as f:
        r=csv.reader(f); next(r)
        for row in r:
            if row[2] in want:
                dist[int(row[1])]+=1; p=pid(row[3])
                if p and int(row[1])>=minconf: out.append((want[row[2]],p,row[4]))
    return out,dist
def tsv(z):
    zf=zipfile.ZipFile(D+z); return csv.DictReader(io.TextIOWrapper(zf.open(zf.namelist()[0]),encoding='utf8'),delimiter='\t')
def owners(pats):
    loc={r['location_id']:r['disambig_country'] for r in tsv('g_location_disambiguated.tsv.zip')}
    own=collections.defaultdict(list)
    for r in tsv('g_assignee_disambiguated.tsv.zip'):
        if r['patent_id'] in pats: own[r['patent_id']].append(loc.get(r['location_id']) or None)
    return own
def patent_cells(recs, links, cites, own, ts=True, min_records=5):
    """Country x cohort year retention at the patent stage. Same construction as build.retention_cells: each patent
    counts once per cohort year whose records reach it through a cited paper; ownership fractional over assignees with a known country."""
    recn=collections.Counter((r['iso'],r['year']) for r in recs.values() if r['iso'] and r['year']); rtot=collections.Counter()
    for (c,y),n in recn.items(): rtot[y]+=n
    bypaper=collections.defaultdict(set)
    for p,a in links:
        r=recs.get(a)
        if r and r['iso'] and r['year']: bypaper[p].add(r['year'])
    credit=collections.Counter(); tot=collections.Counter(); seen=set()
    for p,pat,_ in cites:
        cs=[sov(c,ts) for c in own.get(pat,[]) if c]
        if not cs: continue
        for y in bypaper.get(p,()):
            if (pat,y) in seen: continue
            seen.add((pat,y))
            for c in cs: credit[(c,y)]+=1/len(cs); tot[y]+=1/len(cs)
    out=[]
    for (c,y),n in recn.items():
        if n<min_records or not tot[y]: continue
        ratio=(credit[(c,y)]/tot[y])/(n/rtot[y]); out.append({'country':c,'year':y,'records':n,'ratio':ratio,'y':math.asinh(ratio)})
    return out
