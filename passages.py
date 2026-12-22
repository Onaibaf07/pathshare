"""Validation sample (Addendum 4): 1,000 route A links, one per paper, at least 40 per virus where available, the rest proportional.
Records are drawn before any outcome is computed. Resumable."""
import json,random,re,time,os,requests,run_analysis as ra
SEED=20261221; OUT='passages.jsonl'
def frame():
    V=ra.viruses(); rng=random.Random(SEED); F={}
    for n,v in V.items():
        r,A,B,o,s=v; by={}
        for p,a in sorted(A):
            if a in r: by.setdefault(p,[]).append(a)
        L=[(p,rng.choice(a)) for p,a in sorted(by.items())]; L=[{'virus':n,'pmid':p,'acc':a,'reuse':(p,a) not in B} for p,a in L]; rng.shuffle(L); F[n]=L
    return F
def alloc(F,n=1000,m=40):
    k={v:min(m,len(L)) for v,L in F.items()}; rest={v:len(L)-k[v] for v,L in F.items()}; free=n-sum(k.values()); T=sum(rest.values())
    return {v:min(len(F[v]),k[v]+(free*rest[v]//T if T else 0)) for v in F}
if __name__=='__main__':
    F=frame(); K=alloc(F); done={(x['virus'],x['pmid']) for x in map(json.loads,open(OUT))} if os.path.exists(OUT) else set()
    got={}; 
    if os.path.exists(OUT):
        for x in map(json.loads,open(OUT)): got[x['virus']]=got.get(x['virus'],0)+bool(x['passage'])
    f=open(OUT,'a'); S=requests.Session(); U='https://www.ebi.ac.uk/europepmc/webservices/rest/'
    for v,L in F.items():
        for x in L:                       # papers without retrievable passage are logged and replaced by the next in random order
            if got.get(v,0)>=K[v]: break
            if (v,x['pmid']) in done: continue
            ps=None
            for t in range(4):
                try:
                    j=S.get(U+'search',params=dict(query=f"EXT_ID:{x['pmid']} AND SRC:MED",format='json',resultType='lite'),timeout=60).json(); pmc=(j['resultList']['result'] or [{}])[0].get('pmcid')
                    if pmc:
                        r=S.get(U+pmc+'/fullTextXML',timeout=90)
                        if r.status_code==200:
                            t_=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',r.text)); i=t_.find(x['acc'])
                            if i>=0: ps=t_[max(0,i-300):i+300]
                    break
                except Exception: time.sleep(5*(t+1))
            f.write(json.dumps({**x,'passage':ps})+'\n'); f.flush(); got[v]=got.get(v,0)+bool(ps); time.sleep(.15)
    print('ALL DONE',sum(got.values()),K)
