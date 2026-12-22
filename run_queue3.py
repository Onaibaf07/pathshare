"""Addendum 5: remaining viruses. Records and route B through the registered functions; paper search with logged retries."""
import papers_small,json,os,shutil,time,collect,linkb_ckpt,requests
from run_queue2_list import Q
def log(*a):
    s=time.strftime('%F %T ')+' '.join(map(str,a)); print(s,flush=True); open('execution3.log','a').write(s+'\n')
def total(t):
    for k in range(9):
        try: return requests.get(f'https://api.ncbi.nlm.nih.gov/datasets/v2/virus/taxon/{t}/dataset_report?page_size=1',timeout=60).json()['total_count']
        except Exception: time.sleep(10)
for name,tax,q in Q:
    d=f'data/{name}'; os.makedirs(d,exist_ok=True)
    if os.path.exists(f'{d}/linksB.json') and os.path.exists(f'{d}/epmc_papers.json'): continue
    n=total(tax); r=f'{d}/records.jsonl'
    for k in range(5):
        if os.path.exists(r) and sum(1 for _ in open(r))==n: break
        try: collect.records(tax,r)
        except Exception as e: log('retry records',name,e); time.sleep(20)
    got=sum(1 for _ in open(r)); assert got==n,(name,got,n)
    if not os.path.exists(f'{d}/linksB.json'): linkb_ckpt.run(d)
    log('RECORDS+B',name,got,'of',n)
    p=f'{d}/epmc_papers.json'
    if not os.path.exists(p):
        if q=='influenza': shutil.copy('data/flu_h3n8/epmc_papers.json',p)
        else:
            for k in range(40):
                try: v=papers_small.epmc_papers(f'{q} AND ACCESSION_TYPE:gen'); json.dump(v,open(p,'w')); log('PAPERS',name,len(v)); break
                except Exception as e: log('search unavailable, retry',name); time.sleep(60)
log('QUEUE3 FINISHED')
