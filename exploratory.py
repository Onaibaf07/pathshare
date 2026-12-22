"""Exploratory, written after the registered results were seen (Addendum 7). (A) mechanical benchmark for H1; (B) paper-patent pairs; (C) totals by income group."""
import sys,json,pickle,os,random,collections,math,numpy as np
MAIN=[a for a in sys.argv if a.startswith('--main')]; import run_analysis as ra, analysis as an, patents as pt, covariates as cv
from build import authors,sov
V=ra.viruses(); low,_,_,pop,_=cv.wb(); M=ra.MAIN; AL=ra.ALL
if not os.path.exists('pat.pkl'):
    want=json.load(open('data/oa_ids.json')); cites,_=pt.citations(want,5); P={c[1] for c in cites}; own=dict(pt.owners(P)); py={r['patent_id']:int(r['patent_date'][:4]) for r in pt.tsv('g_patent.tsv.zip') if r['patent_id'] in P}; pickle.dump((cites,own,py),open('pat.pkl','wb'))
cites,own,py=pickle.load(open('pat.pkl','rb')); R={}
def slope(own_,drop=()):
    S=[]
    for n,v in V.items():
        r={a:x for a,x in v[0].items() if x['iso'] not in drop}
        S+=an.stage_panel(CA[n,drop],an.patent_cells(r,ra.lk(v,AL),cites,own_,py),n)
    a=np.mean([x['y'] for x in S if x['stage']=='authorship']); p=[x for x in S if x['stage']=='patent']; return np.mean([x['y'] for x in p])-a, np.mean([x['ratio']==0 for x in p])
CA={}
for drop in ((),('US',)):
    for n,v in V.items(): CA[n,drop]=an.authorship_cells({a:x for a,x in v[0].items() if x['iso'] not in drop},ra.lk(v,M),v[3],last=2014)
oa={}; 
for v in V.values(): oa.update(v[3])
AU={p:authors(oa,p,True) for p in {c[0] for c in cites} if p in oa}; bp=collections.defaultdict(list)
for p,pat,_ in cites:
    if AU.get(p) and any(own.get(pat,[])): bp[pat].append(p)
rng=random.Random(20261222)
for drop in ((),('US',)):
    obs=slope(own,drop); N=[]
    for _ in range(300):
        o={}
        for pat,ps in bp.items():
            au=[x['c'] for x in AU[rng.choice(ps)] if x['c']]
            if au: o[pat]=[rng.choice(list(rng.choice(au)))]
        N.append(slope(o,drop))
    d=[x[0] for x in N]; R['A_'+('without_US' if drop else 'all')]={'observed_slope':obs[0],'observed_zero_share':obs[1],'null_mean':float(np.mean(d)),'null_2.5_97.5':[float(np.percentile(d,q)) for q in (2.5,97.5)],'null_zero_share':float(np.mean([x[1] for x in N])),'p_lower':(1+sum(x<=obs[0] for x in d))/301,'mechanical_share':float(np.mean(d)/obs[0])}
# B: for each country of collection x patent citing a paper linked to its records
def pairs(mode,ex=()):
    U=set()
    ct=collections.defaultdict(set)
    for p,pat,_ in cites: ct[p].add(pat)
    for n,v in V.items():
        for p,a in ra.lk(v,mode):
            r=v[0].get(a)
            if r and p in ct and r['iso'] not in ex: U.add((p,r['iso']))
    rows=[]
    for p,c in U:
        au=AU.get(p)
        if not au: continue
        d=sum(1/len(x['c']) for x in au if c in x['c'])/len(au)
        for pat in ct[p]:
            cs=[sov(o,True) for o in own.get(pat,[]) if o]
            if cs and py.get(pat): rows.append((c,p,pat,d,cs.count(c)/len(cs),any(c in x['c'] for x in au)))
    return rows
def sm(rows):
    if not rows: return None
    w=collections.Counter(c for c,*_ in rows); cl=collections.defaultdict(list)
    for x in rows: cl[x[0]].append(x)
    ks=sorted(cl); r=np.random.default_rng(1); f=lambda L:(np.mean([x[3] for x in L]),np.mean([x[4] for x in L])); B=[f([x for k in r.choice(ks,len(ks)) for x in cl[k]]) for _ in range(500)]
    a,o=f(rows); return {'pairs':len(rows),'countries':len(ks),'papers':len({x[1] for x in rows}),'patents':len({x[2] for x in rows}),'domestic_author_share':a,'any_domestic_author':float(np.mean([x[5] for x in rows])),'domestic_owner_share':o,'owner_ci':[float(np.percentile([b[1] for b in B],q)) for q in (2.5,97.5)],'author_ci':[float(np.percentile([b[0] for b in B],q)) for q in (2.5,97.5)]}
for m in ('B','reuse'):
    for nm,g in (('all',lambda c:True),('without_US',lambda c:c!='US'),('low',lambda c:low.get(c)==1),('other_without_US',lambda c:low.get(c)==0 and c!='US')):
        R[f'B_{m}_{nm}']=sm([x for x in pairs(m) if g(x[0])])
# C totals, cohorts to 2014, matched follow-up
G=lambda c:'US' if c=='US' else {1:'low',0:'other'}.get(low.get(c),'unclassified'); T={k:collections.Counter() for k in ('records','authorship','patents')}
for n,v in V.items():
    for a,x in v[0].items():
        if x['year']<=2014: T['records'][G(x['iso'])]+=1
    seen=set(); yr=collections.defaultdict(set)
    for p,a in ra.lk(v,M):
        x=v[0].get(a)
        if x and x['year']<=2014 and v[3].get(p,{}).get('year') and x['year']-1<=v[3][p]['year']<=x['year']+5: seen.add(p)
    for p,a in ra.lk(v,AL):
        x=v[0].get(a)
        if x and x['year']<=2014: yr[p].add(x['year'])
    for p in seen:
        au=authors(v[3],p,True)
        for z in au or []:
            for c in z['c']: T['authorship'][G(c)]+=1/len(au)/len(z['c'])
    sp=set()
    for p,pat,_ in cites:
        cs=[sov(o,True) for o in own.get(pat,[]) if o]
        if pat in sp or not cs or not py.get(pat) or not any(y<=py[pat]<=y+10 for y in yr.get(p,())): continue
        sp.add(pat)
        for c in cs: T['patents'][G(c)]+=1/len(cs)
R['C_totals_pct']={k:{g:round(100*x/sum(t.values()),1) for g,x in t.items()} for k,t in T.items()}; R['C_totals_n']={k:round(sum(t.values())) for k,t in T.items()}
json.dump(R,open(f'exploratory_{M}.json','w'),indent=1); print(json.dumps(R,indent=0))
