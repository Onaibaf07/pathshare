"""Checkpointed wrapper: calls the registered collect.genbank_refs on blocks of 1000 accessions and saves each block.
Same function, same request, same order; only the storage of partial results differs. A block with a failed batch is redone."""
import sys, json, os, io, contextlib, time
from collect import genbank_refs
def run(d):
    if os.path.exists(f'{d}/linksB.json') or not os.path.exists(f'{d}/records.jsonl'): return
    accs=sorted({json.loads(l)['acc'] for l in open(f'{d}/records.jsonl')}); os.makedirs(f'{d}/ck',exist_ok=True); N=(len(accs)-1)//1000+1
    for i in range(N):
        p=f'{d}/ck/{i}.json'
        if os.path.exists(p): continue
        for k in range(6):
            b=io.StringIO(); t=time.time()
            with contextlib.redirect_stdout(b): r=genbank_refs(accs[i*1000:(i+1)*1000])
            if 'failed' not in b.getvalue(): break
            time.sleep(20)
        else: raise SystemExit(f'block {i} keeps failing')
        json.dump(sorted(r),open(p+'.t','w')); os.rename(p+'.t',p); print(d,'block',i+1,'of',N,len(r),round(time.time()-t),'s',flush=True)
    L=set()
    for i in range(N): L|={tuple(x) for x in json.load(open(f'{d}/ck/{i}.json'))}
    json.dump(sorted(L),open(f'{d}/linksB.json','w')); print('linksB.json done (checkpointed)',flush=True)
if __name__=='__main__': run(sys.argv[1])
