import json,collections,sys
from patents import *
d='../pathshare/pilot'; recs,A,B,oa=load(d); reuse=A-B
ids=openalex_ids(oa); allc,dist=citations(ids,1)  # threshold set to 5 afterwards (Addendum 1); print('conf dist',sorted(dist.items()))
pats={x[1] for x in allc}; own=owners(pats)
print('patents',len(pats),'com titular',len(own),'com pais',sum(any(v) for v in own.values()))
C=collections.Counter()
for p in pats:
    cs=[sov(c) for c in own.get(p,[]) if c]
    for c in cs: C[c]+=1/len(cs)
T=sum(C.values()); print('titulares',[(c,round(100*n/T,1)) for c,n in C.most_common(10)])
cells=patent_cells(recs,A|B,allc,own); print('cells',len(cells),'zero',sum(x['ratio']==0 for x in cells))
