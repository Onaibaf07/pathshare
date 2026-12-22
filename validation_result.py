import json,math,collections
s1=''.join(open('labels1.txt').read().split()); s2=''.join(open('labels2.txt').read().split()); assert len(s1)==996 and len(s2)==200,(len(s1),len(s2))
L=[json.loads(l) for l in open('passages.jsonl')]; o=json.load(open('orders.json')); A={i:s1[n] for n,i in enumerate(o['o1'])}; m=dict(a='G',b='R',c='M',d='U'); B={i:m[s2[n]] for n,i in enumerate(o['o2'][:200])}
def wil(k,n,z=1.96): p=k/n; d=1+z*z/n; c=p+z*z/2/n; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n); return [round(x,3) for x in (p,(c-h)/d,(c+h)/d)]
k=[(A[i],B[i]) for i in B]; po=sum(a==b for a,b in k)/200; ca=collections.Counter(a for a,_ in k); cb=collections.Counter(b for _,b in k); pe=sum(ca[x]*cb[x] for x in 'GRMU')/200**2
R=[A[i] for i in A if L[i]['reuse']]; N=[A[i] for i in A if not L[i]['reuse']]; cr=collections.Counter(R); cn=collections.Counter(N); n=len(R)-cr['U']
res={'n':996,'labels':collections.Counter(A.values()),'link_precision':wil(996,996),'reuse_links':len(R),'reuse_labels':cr,'reuse_precision':wil(cr['R'],n),'not_generated_precision':wil(cr['R']+cr['M'],n),
 'both_routes_links':len(N),'both_routes_labels':cn,'agreement':round(po,3),'kappa':round((po-pe)/(1-pe),3),'n_double':200}
bv={}
for i in A:
    if L[i]['reuse'] and A[i]!='U': bv.setdefault(L[i]['virus'],[]).append(A[i])
res['by_virus']={v:{'n':len(x),'reused':round(x.count('R')/len(x),2),'generated':round(x.count('G')/len(x),2)} for v,x in bv.items()}
json.dump(res,open('validation.json','w'),indent=1); print(json.dumps(res,indent=1))
with open('passage_labels.csv','w') as f:
    f.write('virus,pmid,accession,route_B,prompt1,prompt2\n')
    for i in range(996): f.write(','.join([L[i]['virus'],L[i]['pmid'],L[i]['acc'],str(not L[i]['reuse']),A[i],B.get(i,'')])+'\n')
