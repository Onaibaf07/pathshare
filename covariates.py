"""Addendum 4: country covariates. Income group fixed at 2010 GNI per capita (Atlas) with the World Bank FY2012 thresholds."""
import re,json,pycountry,collections
def nagoya():
    rows=open('cov/signatories.html').read().split('_CCountryName"')[1:]; g={}; ids=rows
    for r in rows:
        cc=re.search(r'country=([a-z]{2})',r); d=re.search(r'_DAbsPartyDate"[^>]*>([^<]*)<',r)
        if cc and d and re.match(r'\d{4}',d.group(1).strip()): g[cc.group(1).upper()]=d.group(1).strip()
    return g,len(ids)
def wb():
    cty={x['id']:x['iso2Code'] for x in json.load(open('cov/wb_country.json')) if x['region']['value']!='Aggregates'}
    def ser(i):
        s=collections.defaultdict(dict)
        for x in json.load(open(f'cov/{i}.json')):
            if x['value'] is not None and x['countryiso3code'] in cty: s[cty[x['countryiso3code']]][int(x['date'])]=x['value']
        return s
    gni,rd,rs,pop=[ser(i) for i in ('NY.GNP.PCAP.CD','GB.XPD.RSDV.GD.ZS','SP.POP.SCIE.RD.P6','SP.POP.TOTL')]
    low={}
    for c in cty.values():
        y=min(gni[c],key=lambda k:(abs(k-2010),k),default=None)
        if y and abs(y-2010)<=3: low[c]=int(gni[c][y]<=3975)
    m=lambda s,c:(lambda v:sum(v)/len(v) if v else None)([s[c][y] for y in range(1996,2016) if y in s[c]])
    return low,{c:m(rd,c) for c in cty.values()},{c:m(rs,c) for c in cty.values()},pop,cty
if __name__=='__main__':
    g,n=nagoya(); low,rd,rs,pop,cty=wb(); print('Nagoya: linhas',n,'partes',len(g),'anos',sorted(collections.Counter(v[:4] for v in g.values()).items()))
    print({c:g.get(c) for c in ('BR','IN','AL','FR','US','CN','ID')}); print('renda',len(low),'baixa/media-baixa',sum(low.values()),{c:low.get(c) for c in ('BR','IN','ID','TH','CN','NG')})
    print('P&D',sum(v is not None for v in rd.values()),'pesq',sum(v is not None for v in rs.values()),'ambos',sum(rd[c] is not None and rs[c] is not None for c in rd),'dos quais baixa',sum(rd[c] is not None and rs[c] is not None and low.get(c)==1 for c in rd))
