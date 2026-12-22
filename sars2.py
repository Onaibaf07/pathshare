"""SARS-CoV-2 records (Addendum 2): streamed, one compact gz file per 200 pages, resumable by page token."""
import json,gzip,os,time,urllib.parse,sys
from collect import get
D='data/sars2'; os.makedirs(D,exist_ok=True); st=f'{D}/state.json'
S=json.load(open(st)) if os.path.exists(st) else {'tok':None,'part':0,'n':0,'done':False}
while not S['done']:
    rows=[]; tok=S['tok']
    for _ in range(200):
        r=get('https://api.ncbi.nlm.nih.gov/datasets/v2/virus/taxon/2697049/dataset_report?page_size=1000'+(f'&page_token={urllib.parse.quote(tok)}' if tok else ''))
        if r is None: sys.exit('page failed; restart resumes at last saved part')
        j=r.json()
        for x in j.get('reports',[]):
            g=(x.get('location') or {}).get('geographic_location','')
            rows.append('\t'.join([x['accession'].split('.')[0],(x.get('release_date') or '')[:10],(x.get('isolate') or {}).get('collection_date','') or '',g.split(':')[0].strip(),(x.get('submitter') or {}).get('country','') or '']))
        tok=j.get('next_page_token')
        if not tok: S['done']=True; break
    p=f"{D}/part{S['part']:04d}.tsv.gz"
    with gzip.open(p+'.t','wt') as f: f.write('\n'.join(rows)+'\n')
    os.rename(p+'.t',p); S.update(tok=tok,part=S['part']+1,n=S['n']+len(rows)); json.dump(S,open(st+'.t','w')); os.rename(st+'.t',st)
    print(time.strftime('%T'),S['part'],S['n'],flush=True)
