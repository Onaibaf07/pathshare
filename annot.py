"""Addendum 5: route A rescan. One pass over the union of screened papers; every failed batch is retried and logged; nothing is dropped silently."""
import json,glob,os,time,requests,concurrent.futures as cf,sys
def ids():
    s=set()
    for f in glob.glob('data/*/epmc_papers.json'): s|={f"{p['src']}:{p['id']}" for p in json.load(open(f))}
    return sorted(s)
def main():
    P='annot.jsonl'; done=set()
    if os.path.exists(P):
        for l in open(P):
            try: done.add(json.loads(l)[0])
            except Exception: pass
    todo=[i for i in ids() if i not in done]; print('artigos',len(done)+len(todo),'faltam',len(todo),flush=True); S=requests.Session(); S.headers['User-Agent']='pathshare/0.1 (academic study)'
    def one(ch):
        for k in range(8):
            try:
                r=S.get("https://www.ebi.ac.uk/europepmc/annotations_api/annotationsByArticleIds",params={"articleIds":",".join(ch),"type":"Accession Numbers","format":"JSON"},timeout=90)
                if r.status_code==200:
                    g={}
                    for a in r.json(): g.setdefault(f"{a['source']}:{a['extId']}",set()).update((x.get('exact') or '').strip().split('.')[0].upper() for x in a.get('annotations',[]))
                    return ch,g
            except Exception: pass
            time.sleep(min(60,3*2**k))
        return ch,None
    f=open(P,'a'); bad=0; n=0; t=time.time()
    with cf.ThreadPoolExecutor(6) as ex:
        B=[todo[i:i+8] for i in range(0,len(todo),8)]
        for j in range(0,len(B),240):
            for ch,g in ex.map(one,B[j:j+240]):
                if g is None: bad+=1; print('FALHA',ch,flush=True); continue
                for i in ch: f.write(json.dumps([i,sorted(g.get(i,[]))])+'\n')
                n+=len(ch)
            f.flush(); print(n,'de',len(todo),round(time.time()-t),'s falhas',bad,flush=True)
    print('ANNOT DONE' if not bad else 'ANNOT INCOMPLETE',bad,flush=True)
if __name__=='__main__': main()
