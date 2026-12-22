"""Addendum 4: single script producing every registered test. python run_analysis.py [--dry] ; --dry uses the pilot virus split into fake viruses."""
import sys, json, gzip, glob, os, random, math, collections, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
sys.path.insert(0,'../reg'); import analysis as an, patents as pt, covariates as cv, build
from models import *; from pathshare import did_contrast
DRY='--dry' in sys.argv; MAIN='B' if '--main=B' in sys.argv else 'reuse'; ALL='B' if MAIN=='B' else 'all'; OUT={'main_link_set':MAIN}
import statsmodels.formula.api as smf
FLU=['h3n8','h5n1','h5n2','h5n5','h5n6','h5n8','h7n2','h7n3','h7n4','h7n7','h7n9','h9n2','h10n3','h10n8']
def loadv(dirs, bounds=False):
    R,A,B,O={}, set(), set(), {}
    for d in dirs:
        r,a,b,o=build.load(d)
        if bounds:
            for x in r.values(): x['iso']=x['iso'] or x['sub_iso']
        R.update(r); A|=a; B|=b; O.update(o)
    return an.eligible(R),A,B,O,set().union(*[{p['pmid'] for p in json.load(open(f'{d}/epmc_papers.json')) if p.get('pmid')} for d in dirs])
def sars2():
    R={}
    for f in sorted(glob.glob('data/sars2/part*.gz')):
        for l in gzip.open(f,'rt'):
            q=l.rstrip('\n').split('\t')
            if q[1][:4] and int(q[1][:4])<=2020:
                c=build.sov(build.iso(q[3])); R[q[0]]={'iso':c,'year':int(q[1][:4]),'cyear':int(q[2][:4]) if q[2][:4].isdigit() else None,'collection':q[2],'release':q[1],'sub_iso':build.sov(build.iso(q[4]))}
    A={tuple(x) for x in json.load(open('data/sars2/linksA.json'))}; B={tuple(x) for x in json.load(open('data/sars2/linksB.json'))}
    return an.eligible(R),A,B,json.load(open('data/sars2/openalex.json')),set()
def viruses(bounds=False, flu=FLU):
    if DRY:
        r,A,B,o,s=loadv(['../pathshare/pilot'],bounds); rng=random.Random(1); lab={a:rng.choice(['influenza','v1','v2']) for a in r}
        return {v:({a:x for a,x in r.items() if lab[a]==v},A,B,o,s) for v in ('influenza','v1','v2')}
    V={v:loadv([f'data/{v}'],bounds) for v in ('nipah','marburg','zika','lassa','ebola','yellow_fever','mpox','dengue','sarsr','mers')}
    V['influenza']=loadv([f'data/flu_{x}' for x in flu],bounds); return V
def lk(v,mode):
    r,A,B,o,s=v; return {'reuse':A-B,'A':A,'B':B,'all':A|B}[mode]
def apanel(V,mode=MAIN,fu=5,last=None,drop=(),dom=False):
    rows=[]
    for n,v in V.items():
        r={a:x for a,x in v[0].items() if x['iso'] not in drop and (not dom or x['sub_iso']==x['iso'])}
        rows+=[dict(c,virus=n) for c in an.authorship_cells(r,lk(v,mode),v[3],fu=fu,last=last or an.P_LAST-fu)]
    return pd.DataFrame(rows)
def mixed(d,rhs,term):
    """Registered mixed model; optimizer fallback; country-clustered OLS always reported beside it (Addendum 4)."""
    d=d.assign(s=d.stage.map({'authorship':0,'patent':1})); f='y ~ '+rhs+(' + C(virus)' if d.virus.nunique()>1 else ''); r={}
    for m in ('bfgs','lbfgs','cg','powell','nm'):
        try: x=smf.mixedlm(f,d,groups=d['country']).fit(reml=False,method=m,maxiter=2000)
        except Exception: continue
        if x.converged and np.isfinite(x.bse[term]): r={'estimate':x.params[term],'se':x.bse[term],'p':x.pvalues[term],'optimizer':m,'country_var':float(x.cov_re.iloc[0,0])}; break
    o=smf.ols(f,d).fit(cov_type='cluster',cov_kwds={'groups':d.country.astype('category').cat.codes})
    c={'estimate':o.params[term],'se':o.bse[term],'p':o.pvalues[term]}
    return {**(r or {**c,'optimizer':'none converged, clustered OLS used'}),'n':len(d),'countries':int(d.country.nunique()),'clustered_OLS':c}
def safe(f,*a,**k):
    try:
        x=f(*a,**k); return json.loads(json.dumps(x,default=lambda z: None if z is None else float(z)))
    except Exception as e: return {'not_estimable':f'{type(e).__name__}: {e}'}
def summ(V,mode):
    out={}
    for n,(r,A,B,o,s) in V.items():
        u=build.paper_country_units(r,lk(V[n],mode),o); k=len(u)
        out[n]={'units':k,**({'any':round(100*sum(x['any'] for x in u)/k,1),'first_last':round(100*sum(x['first_last'] for x in u)/k,1),'fractional':round(100*sum(x['frac'] for x in u)/k,1)} if k else {})}
    return out
if __name__=='__main__':
    V=viruses(); low,rd,rs,pop,cty=cv.wb(); nag,_=cv.nagoya()
    OUT['records']={n:{'eligible':len(v[0]),'countries':len({x['iso'] for x in v[0].values()}),'papers':len({p for p,a in v[1]|v[2] if a in v[0]}),
        'external_deposit_pct':round(100*np.mean([x['sub_iso']!=x['iso'] for x in v[0].values() if x['sub_iso']] or [np.nan]),1)} for n,v in V.items()}
    OUT['reuse']=summ(V,'reuse'); OUT['first_publication']=summ(V,'B')
    # patents
    want={}
    ids='data/oa_ids.json' if not DRY else '/tmp/oa_dry.json'
    pm={p for v in V.values() for p,a in v[1]|v[2] if a in v[0] and p in v[3]}
    if not os.path.exists(ids): json.dump(pt.openalex_ids(pm),open(ids,'w'))
    want=json.load(open(ids)); cites,_=pt.citations(want,5); pats={c[1] for c in cites}; own=pt.owners(pats)
    py={r['patent_id']:int(r['patent_date'][:4]) for r in pt.tsv('g_patent.tsv.zip') if r['patent_id'] in pats}
    OWN=collections.Counter()
    for p in pats:
        cs=[build.sov(c) for c in own.get(p,[]) if c]
        for c in cs: OWN[c]+=1/len(cs)
    OUT['patents']={'citations':len(cites),'patents':len(pats),'dated':len(py),'owner_known':sum(any(own.get(p,[])) for p in pats),'owner_share_pct':[(c,round(100*x/sum(OWN.values()),1)) for c,x in OWN.most_common(8)]}
    def spanel(drop=()):
        rows=[]
        for n,v in V.items():
            r={a:x for a,x in v[0].items() if x['iso'] not in drop}
            rows+=an.stage_panel(an.authorship_cells(r,lk(v,MAIN),v[3],last=2014),an.patent_cells(r,lk(v,ALL),cites,own,py),n)
        return pd.DataFrame(rows)
    def h1(d): return mixed(d,'s','s')
    def h2(d): return mixed(d,'s * low + rd + researchers','s:low')
    def med(d): return {s:{'n':len(g),'median_ratio':round(g.ratio.median(),3),'zero_pct':round(100*(g.ratio==0).mean(),1)} for s,g in d.groupby('stage')}
    S=spanel(); OUT['H1']={**safe(h1,S),'stages':med(S)}
    N=spanel(('US',)); OUT['H1_without_US']={**safe(h1,N),'stages':med(N)}
    q=S.groupby(['country','virus','stage'],as_index=False)[['y','ratio']].mean(); OUT['H1_pooled_years']={**safe(h1,q),'stages':med(q)}
    def cov(d):
        d=d.assign(low=d.country.map(low),rd=d.country.map(rd),researchers=d.country.map(rs)).dropna(subset=['low','rd','researchers'])
        d['researchers']/=1000; return d
    H=cov(S); OUT['H2']={**safe(h2,H),'countries_low':int(H[H.low==1].country.nunique()),'countries_other':int(H[H.low==0].country.nunique())}
    OUT['H2_without_US']=safe(h2,cov(N))
    rec=collections.defaultdict(lambda:[0,0])
    for v in V.values():
        for k,(n,x) in an.income_recall(v[0],v[1],v[2],v[4],low).items(): rec[k][0]+=n; rec[k][1]+=n*x
    OUT['recall_by_income']={('low' if k else 'other'):{'pairs':n,'recall':round(x/n,3)} for k,(n,x) in rec.items() if n}
    # retention by income group
    P=apanel(V); P['low']=P.country.map(low)
    OUT['retention_reuse']={'cells':len(P),'countries':int(P.country.nunique()),'median_all':round(P.ratio.median(),3),'by_low':{str(k):{'cells':len(g),'median':round(g.ratio.median(),3),'zero_pct':round(100*(g.ratio==0).mean(),1)} for k,g in P.groupby('low')},'by_virus':{k:{'cells':len(g),'median':round(g.ratio.median(),3)} for k,g in P.groupby('virus')}}
    # H4a
    OUT['H4a']=safe(did_contrast,P); OUT['H4a_event']=safe(h4a_event_study,P)
    rob={'without_US_CN':apanel(V,drop=('US','CN')),'route_A':apanel(V,'A'),'route_B':apanel(V,'B'),'followup_3':apanel(V,fu=3),'followup_7':apanel(V,fu=7),'domestic_deposits':apanel(V,dom=True),'without_zero_cells':P[P.ratio>0]}
    OUT['H4a_robustness']={k:safe(did_contrast,d) for k,d in rob.items()}
    OUT['H4a_robustness']['missing_country_to_submitter']=safe(did_contrast,apanel(viruses(True)))
    if not DRY:
        OUT['H4a_robustness']['H5N1_H7N9_H9N2_only']=safe(did_contrast,apanel(viruses(flu=['h5n1','h7n9','h9n2'])))
        V2=sars2(); OUT['H4a_robustness']['with_SARS_CoV_2']=safe(did_contrast,apanel({**V,'sars2':V2}))
        OUT['sars2_reuse']=summ({'sars2':V2},'reuse')
    # H4b
    G=P.groupby(['country','year'],as_index=False).y.mean(); G['g']=G.country.map(lambda c: float(nag[c][:4]) if c in nag else np.nan); OUT['H4b']=safe(h4b_staggered,G)
    # H3
    days=collections.defaultdict(list); sh=collections.defaultdict(list)
    for v in V.values():
        a,b=an.speed(v[0],lk(v,MAIN),v[3])
        for k,x in a.items(): days[k]+=x
        for k,x in b.items(): sh[k]+=x
    OUT['H3']=safe(h3_speed,pd.DataFrame([{'country':c,'year':y,'domestic_share':np.mean(sh[c,y]),'median_days':np.median(days[c,y])} for c,y in sh if (c,y) in days]))
    E5=pd.DataFrame(sum([an.ext_share(v[0],lk(v,MAIN),v[3],n) for n,v in V.items()],[]))
    OUT['H5']=safe(h5_emergencies,E5,{'ebola':2014,'zika':2016,'mpox':2022} if not DRY else {'v1':2014})
    p=[OUT[h].get('p') for h in ('H1','H2','H4a')]; pre=OUT['H4a_event'].get('pretrend_p')
    OUT['primary_holm']=dict(zip(('H1','H2','H4a'),holm([1.0 if x is None or x!=x else x for x in p])))
    r=OUT['recall_by_income']; OUT['flags']={'H4a_pretrend_inconclusive':pre is None or pre<0.10,'H2_recall_inconclusive':len(r)<2 or abs(r['low']['recall']-r['other']['recall'])>0.10}
    json.dump(OUT,open('/tmp/dry.json' if DRY else f'results_{MAIN}.json','w'),indent=1); print('ok',list(OUT))
    bad={k:v for k,v in OUT.items() if isinstance(v,dict) and 'not_estimable' in v}; print('nao estimavel:',bad if DRY else list(bad))
