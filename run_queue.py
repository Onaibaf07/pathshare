"""Driver around the frozen collect.py. Resumable; checks record completeness and logs every failure."""
import subprocess, json, os, time, requests, hashlib, sys
assert hashlib.sha256(open('collect.py','rb').read()).hexdigest().startswith('f31bfc035146e82e')
Q=[('nipah',3052225,'nipah'),('marburg',3044783,'marburg'),('zika',64320,'zika'),('lassa',3052310,'lassa'),('ebola',3044781,'ebola'),('yellow_fever',3046277,'"yellow fever"'),('mpox',10244,'(monkeypox OR mpox)'),('dengue',3052464,'dengue')]
def log(*a):
    s=time.strftime('%F %T ')+' '.join(map(str,a)); print(s,flush=True); open('execution.log','a').write(s+'\n')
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
    with open(f'{d}/log.txt','a') as f: rc=subprocess.call([sys.executable,'-u','collect.py',str(tax),q,d],stdout=f,stderr=subprocess.STDOUT)
    got=sum(1 for _ in open(r)) if os.path.exists(r) else 0
    fails=open(f'{d}/log.txt').read().count('failed')
    log('END',name,'rc',rc,'records',got,'of',n,'route-B failed batches',fails)
log('QUEUE FINISHED')
