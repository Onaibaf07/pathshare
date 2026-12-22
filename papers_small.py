"""Same query as collect.epmc_papers with smaller pages (the service returned 503 for pages of 1000); checks the total against hitCount."""
import requests,time
def epmc_papers(query,size=200):
    cur,out,S='*',{},requests.Session()
    while True:
        for k in range(10):
            try:
                r=S.get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",params={"query":query,"format":"json","resultType":"lite","pageSize":size,"cursorMark":cur},timeout=120)
                if r.status_code==200 and 'hitCount' in r.json(): break
            except Exception: pass
            time.sleep(3*(k+1))
        else: raise RuntimeError('search failed')
        j=r.json(); rs=j['resultList']['result']
        for p in rs: out[p['source'],p['id']]={"id":p["id"],"src":p["source"],"pmid":p.get("pmid",""),"year":p.get("pubYear","")}
        n=j.get('nextCursorMark')
        if not rs or not n or n==cur: break
        cur=n
    print('hitCount',j['hitCount'],'obtidos',len(out),flush=True); assert abs(j['hitCount']-len(out))<=0.002*j['hitCount']; return list(out.values())
