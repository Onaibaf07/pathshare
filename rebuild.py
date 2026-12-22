"""Addendum 5: rebuild route A, OpenAlex and links for every virus from annot.jsonl; keep the first version and report the difference."""
import json,glob,os,collect,shutil,time
S=collect.S; ann={}
for l in open('annot.jsonl'): i,a=json.loads(l); ann[i]=a
OA={}
if os.path.exists('oa_all.json'): OA=json.load(open('oa_all.json'))
rep={}; todo=set(); NEW={}
for d in sorted(glob.glob('data/*')):
    if d.endswith('sars2') or not os.path.exists(f'{d}/linksB.json'): continue
    P=json.load(open(f'{d}/epmc_papers.json')); acc={json.loads(l)['acc'] for l in open(f'{d}/records.jsonl')}
    miss=[1 for p in P if f"{p['src']}:{p['id']}" not in ann]; assert not miss,(d,len(miss))
    A=sorted({(p['pmid'],a) for p in P if p.get('pmid') for a in ann[f"{p['src']}:{p['id']}"] if a in acc}); nop=sum(a in acc for p in P if not p.get('pmid') for a in ann[f"{p['src']}:{p['id']}"])
    B=[tuple(x) for x in json.load(open(f'{d}/linksB.json'))]; old=set()
    if os.path.exists(f'{d}/links.json') and not os.path.exists(f'{d}/links_v0.json'): shutil.copy(f'{d}/links.json',f'{d}/links_v0.json')
    if os.path.exists(f'{d}/links_v0.json'): old={tuple(x) for x in json.load(open(f'{d}/links_v0.json'))['A']}
    if os.path.exists(f'{d}/openalex.json'): OA.update(json.load(open(f'{d}/openalex.json')))
    rep[d]={'records':len(acc),'papers_screened':len(P),'A_first':len(old),'A_rescan':len(A),'recovered':len(set(A)-old) if old else None,'only_in_first':len(old-set(A)),'B':len(B)}
    NEW[d]=(A,B,nop); todo|={p for p,_ in A}|{p for p,_ in B}
need=sorted(todo-set(OA)); print('OpenAlex a buscar',len(need),flush=True); bad=0
for i in range(0,len(need),50):
    for k in range(8):
        r=collect.get('https://api.openalex.org/works',params={'filter':'pmid:'+'|'.join(need[i:i+50]),'per-page':50,'select':'id,ids,publication_year,authorships'})
        if r is not None: break
        time.sleep(10)
    else: bad+=1; print('FALHA OpenAlex',i,flush=True); continue
    for w in r.json()['results']:
        pm=((w.get('ids') or {}).get('pmid') or '').rstrip('/').split('/')[-1]
        OA[pm]={'year':w.get('publication_year'),'authors':[{'pos':a.get('author_position'),'countries':a.get('countries') or []} for a in w.get('authorships',[])]}
    time.sleep(.15)
json.dump(OA,open('oa_all.json','w')); assert not bad
for d,(A,B,nop) in NEW.items():
    ps={p for p,_ in A}|{p for p,_ in B}; json.dump({p:OA[p] for p in ps if p in OA},open(f'{d}/openalex.json','w')); json.dump({'A':A,'B':B,'A_nopmid':nop},open(f'{d}/links.json','w'))
    rep[d]['linked_papers']=len(ps); rep[d]['not_in_openalex']=sum(p not in OA for p in ps)
json.dump(rep,open('rebuild_report.json','w'),indent=1)
for d,x in rep.items(): print(d,x)
print('REBUILD DONE')
