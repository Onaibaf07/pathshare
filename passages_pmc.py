"""Addendum 6: same frame, seed, order and allocation as passages.py; full text from PubMed Central (NCBI) in batches instead of the Europe PMC full-text service."""
import json,re,time,requests,passages as P
def fetch(pmcs):
    for k in range(6):
        try:
            r=requests.post('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi',data={'db':'pmc','id':','.join(x[3:] for x in pmcs),'retmode':'xml'},timeout=180)
            if r.status_code==200 and '<pmc-articleset' in r.text: break
        except Exception: pass
        time.sleep(5*(k+1))
    else: raise SystemExit('efetch keeps failing')
    out={}
    for a in re.split(r'(?=<article[ >])',r.text)[1:]:
        p=re.search(r'pub-id-type="pmid">(\d+)',a)
        if p: out.setdefault(p.group(1),a)
    return out
if __name__=='__main__':
    F=P.frame(); K=P.alloc(F); m=json.load(open('pmcmap.json')); rep={}; f=open('passages.jsonl','w')
    for v,L in F.items():
        got=0; i=0; c={'frame':len(L),'target':K[v],'no_pmcid':0,'no_text_or_accession':0}
        while got<K[v] and i<len(L):
            b=L[i:i+20]; i+=20; T=fetch([m[x['pmid']] for x in b if x['pmid'] in m]) if any(x['pmid'] in m for x in b) else {}
            for x in b:
                if got>=K[v]: break
                if x['pmid'] not in m: c['no_pmcid']+=1; continue
                t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',T.get(x['pmid'],''))); j=t.find(x['acc'])
                if j<0: c['no_text_or_accession']+=1; continue
                f.write(json.dumps({**x,'passage':t[max(0,j-300):j+300]})+'\n'); got+=1
            time.sleep(.4)
        c['obtained']=got; rep[v]=c; print(v,c,flush=True)
    f.close(); json.dump(rep,open('passages_report.json','w'),indent=1)
