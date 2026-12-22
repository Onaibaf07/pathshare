"""Driver around the frozen collect.py. Resumable; checks record completeness and logs every failure."""
import subprocess, json, os, time, requests, hashlib, sys
assert hashlib.sha256(open('collect.py','rb').read()).hexdigest().startswith('f31bfc035146e82e')
Q=[(n,t,'influenza') for n,t in [('flu_h3n8',119211),('flu_h5n1',102793),('flu_h5n2',119220),('flu_h5n5',465975),('flu_h5n6',329376),('flu_h5n8',232441),('flu_h7n2',119214),('flu_h7n3',119215),('flu_h7n4',325678),('flu_h7n7',119218),('flu_h7n9',333278),('flu_h9n2',102796),('flu_h10n3',352770),('flu_h10n8',286285)]]+[('sarsr',694009,'(SARS-CoV OR "severe acute respiratory syndrome")'),('mers',1335626,'(MERS OR "Middle East respiratory")')]
def log(*a):
    s=time.strftime('%F %T ')+' '.join(map(str,a)); print(s,flush=True); open('execution2.log','a').write(s+'\n')
def total(t):
    for k in range(5):
        try: return requests.get(f'https://api.ncbi.nlm.nih.gov/datasets/v2/virus/taxon/{t}/dataset_report?page_size=1',timeout=60).json().get('total_count')
        except Exception: time.sleep(5)
only=sys.argv[1:]
for name,tax,q in Q:
    if only and name not in only: continue
    d=f'data/{name}'; os.makedirs(d,exist_ok=True)
    if os.path.exists(f'{d}/links.json'): continue
    n=total(tax); r=f'{d}/records.jsonl'
    if os.path.exists(r) and sum(1 for _ in open(r))!=n: os.remove(r)
    log('START',name,'taxon',tax,'expected',n,'query',q)
    # mesma consulta para todos os subtipos de influenza: reaproveita a lista de artigos ja baixada
    src='data/flu_h3n8/epmc_papers.json'
    if q=='influenza' and name!='flu_h3n8' and os.path.exists(src) and not os.path.exists(f'{d}/epmc_papers.json'):
        import shutil; shutil.copy(src,f'{d}/epmc_papers.json')
    with open(f'{d}/log.txt','a') as f:
        p=subprocess.Popen([sys.executable,'-u','collect.py',str(tax),q,d],stdout=f,stderr=subprocess.STDOUT)
        while p.poll() is None and not os.path.exists(f'{d}/linksA_raw.json'): time.sleep(2)
        if p.poll() is None and not os.path.exists(f'{d}/linksB.json'): time.sleep(2); p.kill(); p.wait()
        json.load(open(f'{d}/linksA_raw.json'))
        subprocess.call([sys.executable,'-u','linkb_ckpt.py',d],stdout=f,stderr=subprocess.STDOUT)
    with open(f'{d}/log.txt','a') as f: rc=subprocess.call([sys.executable,'-u','collect.py',str(tax),q,d],stdout=f,stderr=subprocess.STDOUT)
    got=sum(1 for _ in open(r)) if os.path.exists(r) else 0
    fails=open(f'{d}/log.txt').read().count('failed')
    log('END',name,'rc',rc,'records',got,'of',n,'route-B failed batches',fails)
log('QUEUE2 FINISHED')
