"""Addendum 3: assembles the registered measures into the panels that models.py takes, applying the protocol's
follow-up windows and collection cut-off, which build.py did not apply. Pure functions; no confirmatory data read on import."""
import sys, math, collections
sys.path.insert(0,'../reg')
from build import authors, sov
import pandas as pd
P_FU, T_FU, P_LAST, T_LAST, CUT = 5, 10, 2025, 2024, 2024   # last complete year of papers / of patents
def eligible(recs):
    """Country stated; collected (or, if no collection date, released) by 31 December 2024."""
    return {a:r for a,r in recs.items() if r['iso'] and r['year'] and (r['cyear'] or r['year'])<=CUT}
def _den(recs, last):
    n=collections.Counter((r['iso'],r['year']) for r in recs.values() if r['year']<=last); t=collections.Counter()
    for (c,y),k in n.items(): t[y]+=k
    return n,t
def _cells(n,t,credit,tot,min_records):
    out=[]
    for (c,y),k in n.items():
        if k<min_records or not tot[y]: continue
        r=(credit[c,y]/tot[y])/(k/t[y]); out.append({'country':c,'year':y,'records':k,'ratio':r,'y':math.asinh(r)})
    return out
def authorship_cells(recs, links, oa, ts=True, min_records=5, last=P_LAST-P_FU, fu=P_FU):
    n,t=_den(recs,last); credit=collections.Counter(); tot=collections.Counter(); seen=set()
    for p,a in links:
        r=recs.get(a)
        if not r or r['year']>last or (p,r['year']) in seen: continue
        py=oa.get(p,{}).get('year'); au=authors(oa,p,ts)
        if not py or not au or not (r['year']-1<=py<=r['year']+fu): continue
        seen.add((p,r['year']))
        for x in au:
            for c in x['c']: w=1/len(au)/len(x['c']); credit[c,r['year']]+=w; tot[r['year']]+=w
    return _cells(n,t,credit,tot,min_records)
def patent_cells(recs, links, cites, own, pyear, ts=True, min_records=5, last=T_LAST-T_FU, fu=T_FU):
    n,t=_den(recs,last); by=collections.defaultdict(set); credit=collections.Counter(); tot=collections.Counter(); seen=set()
    for p,a in links:
        r=recs.get(a)
        if r and r['year']<=last: by[p].add(r['year'])
    for p,pat,_ in cites:
        cs=[sov(c,ts) for c in own.get(pat,[]) if c]; py=pyear.get(pat)
        if not cs or not py: continue
        for y in by.get(p,()):
            if (pat,y) in seen or not (y<=py<=y+fu): continue
            seen.add((pat,y))
            for c in cs: credit[c,y]+=1/len(cs); tot[y]+=1/len(cs)
    return _cells(n,t,credit,tot,min_records)
def stage_panel(cells_a, cells_t, virus):
    """Matched cells only: country-years present at both stages."""
    k={(x['country'],x['year']) for x in cells_a}&{(x['country'],x['year']) for x in cells_t}
    return [dict(x,virus=virus,stage=s) for s,cs in (('authorship',cells_a),('patent',cells_t)) for x in cs if (x['country'],x['year']) in k]
def ext_share(recs, links, oa, virus, ts=True):
    """H5: share of reuse papers with no author from the country of collection, by publication year."""
    s={}
    for p,a in links:
        r=recs.get(a); au=authors(oa,p,ts); py=oa.get(p,{}).get('year')
        if r and au and py: s[p,r['iso'],py]=not any(r['iso'] in x['c'] for x in au)
    d=collections.defaultdict(list)
    for (p,c,y),v in s.items(): d[c,y].append(v)
    return [{'country':c,'virus':virus,'year':y,'ext_share':sum(v)/len(v),'n':len(v)} for (c,y),v in d.items()]
def speed(recs, links, oa, ts=True):
    """H3: median days from collection (full date required) to release, and share of papers with a domestic author."""
    days=collections.defaultdict(list)
    for r in recs.values():
        if len(r['collection'])>=10:
            try: k=(pd.Timestamp(r['release'])-pd.Timestamp(r['collection'][:10])).days
            except Exception: continue
            if k>=0: days[r['iso'],r['year']].append(k)
    s={}
    for p,a in links:
        r=recs.get(a); au=authors(oa,p,ts)
        if r and au: s[p,r['iso'],r['year']]=any(r['iso'] in x['c'] for x in au)
    d=collections.defaultdict(list)
    for (p,c,y),v in s.items(): d[c,y].append(v)
    return days,d
def income_recall(recs, A, B, screened, low):
    """Recall of text mining by income group (H2 is inconclusive if groups differ by more than 10 points)."""
    h=collections.defaultdict(lambda:[0,0])
    for p,a in B:
        r=recs.get(a)
        if r and p in screened and r['iso'] in low: h[low[r['iso']]][0]+=1; h[low[r['iso']]][1]+=(p,a) in A
    return {k:(n,x/n) for k,(n,x) in h.items()}
