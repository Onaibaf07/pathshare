"""Descriptive product stage (Addendum 3, section 5). --dry shuffles contribution across countries for testing."""
import sys,json,glob,gzip,csv,collections,datetime as dt; import numpy as np,pandas as pd,pycountry
sys.path.insert(0,'../reg'); import build; from models import product_access; import covariates as cv
def run(dry=False):
    n=collections.Counter()
    for f in glob.glob('data/sars2/part*.gz'):
        for l in gzip.open(f,'rt'):
            q=l.rstrip('\n').split('\t')
            if q[1][:10]<='2020-11-30' and q[1][:4]>='2019':
                c=build.sov(build.iso(q[3]))
                if c: n[c]+=1
    v=pd.read_csv('cov/owid_vax.csv',usecols=['iso_code','date','total_vaccinations']); end=pd.to_datetime(v.date).max(); t0=pd.Timestamp('2020-12-02')
    two={x.alpha_3:x.alpha_2 for x in pycountry.countries}; v['iso']=v.iso_code.map(two); v=v.dropna(subset=['iso'])
    first=pd.to_datetime(v[v.total_vaccinations>0].groupby('iso').date.min()); low,_,_,pop,_=cv.wb(); rows=[]
    for c in sorted(set(v.iso)):
        p=pop.get(c,{}).get(2020)
        if c not in low or not p: continue
        e=c in first.index; rows.append({'country':c,'days':max(1,((first[c] if e else end)-t0).days),'event':int(e),'rate':n[c]/p*1e6,'low':low[c]})
    d=pd.DataFrame(rows)
    if dry: d['rate']=np.random.default_rng(0).permutation(d.rate)
    z=d.rate>0; d['quartile']=0; d.loc[z,'quartile']=pd.qcut(d.rate[z],4,labels=[1,2,3,4]).astype(int)
    return {'n':len(d),'contributors':int(z.sum()),'censored':int((d.event==0).sum()),'median_days_by_quartile':d.groupby('quartile').days.median().to_dict(),'cox':product_access(d)}
if __name__=='__main__':
    dry='--dry' in sys.argv; r=run(dry); json.dump(r,open('/tmp/prod.json' if dry else 'results_product.json','w'),indent=1); print(r if dry else 'ok')
