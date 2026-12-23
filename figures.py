import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
try:
    _f=[f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-figure-style/kernel.py")]
    exec(pathlib.Path(_f[0]).read_text(encoding="utf-8"))
except (OSError,IndexError):
    print("figure helpers not loaded"); apply_figure_style=lambda **k:None; panel_letter=check_figure=lambda *a,**k:None
import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
apply_figure_style(sizes=(9,8,7)); J=lambda f:json.load(open(f)); R,Q,X,Y,P=J('results_B.json'),J('results_reuse.json'),J('exploratory_B.json'),J('exploratory_reuse.json'),J('results_product.json')
C={'low':'#B4441A','other':'#7C93A6','US':'#2F4858'}
def save(f,n,w=7.2): f.savefig(f'figs/{n}.png'); check_figure(f,f'figs/{n}.png',final_width_in=w,min_pt=7,pictures=False); plt.close(f)
# Fig 1 (Addendum 15: panel a from the totals, panel b from the corrected rows of results7_pairs.json)
D1=J('results7_pairs.json')['us_orig_B']; T1=D1['totals']
f,(a,b)=plt.subplots(1,2,figsize=(6.9,2.9),gridspec_kw=dict(wspace=.42,width_ratios=[1.15,1]))
st=['records_pct','authorship_pct','patents_pct']; left=np.zeros(3); y=[2,1,0]; CC={'L':C['low'],'O':C['other'],'US':C['US']}
for g,l in (('L','Low and lower-middle income'),('O','Upper-middle and high income, except US'),('US','United States')):
    v=np.array([T1[s_].get(g,0) for s_ in st]); a.barh(y,v,left=left,color=CC[g],height=.55,label=l)
    for k in range(3):
        if v[k]>5: a.text(left[k]+v[k]/2,y[k],f'{v[k]:.0f}',ha='center',va='center',color='black' if g=='O' else 'white',fontsize=8)
    left+=v
a.annotate('0.1',(0.1,.0),(3,-.42),fontsize=8,color=CC['L'])
a.set_yticks(y,['Sequence\nrecords','Paper\nauthorship','US patent\nownership']); a.set_xlabel('Share of total (%)'); a.set_xlim(0,101); a.set_ylim(-.6,2.5); a.legend(loc='lower left',bbox_to_anchor=(-.02,1.02),fontsize=7); panel_letter(a,'a',dx=-.3,dy=1.3)
for k,(t,g) in enumerate((('R2','L'),('R3','O'))):
    d=D1[t]
    for x0,s_,ci in ((0,'author_share','author_ci'),(1,'owner_share','owner_ci')):
        m=100*d[s_]; l,h=[100*z for z in d[ci]]; b.errorbar(x0+(k-.5)*.16,m,yerr=[[m-l],[h-m]],fmt='os'[k],color=CC[g],ms=5,capsize=2.5,lw=1.2)
    b.plot([(k-.5)*.16,1+(k-.5)*.16],[100*d['author_share'],100*d['owner_share']],color=CC[g],lw=1)
b.legend(handles=[plt.Line2D([],[],marker='o',color=CC['L'],ms=5,lw=1,label='Low and lower-middle income'),plt.Line2D([],[],marker='s',color=CC['O'],ms=5,lw=1,label='Upper-middle and high income, except US')],loc='lower left',bbox_to_anchor=(-.02,1.02),fontsize=7)
b.set_xticks([0,1],['Authorship of\nthe cited paper','Ownership of\nthe citing patent']); b.set_xlim(-.4,1.3); b.set_ylim(-2,72); b.set_ylabel('Share held in the country\nof collection (%)'); panel_letter(b,'b',dx=-.3,dy=1.3)
save(f,'fig1')
# Fig 2
f,a=plt.subplots(figsize=(4.2,2.3)); rows=[('First publication, all',X['A_all']),('First publication, without US',X['A_without_US']),('Text-mined links, all',Y['A_all']),('Text-mined links, without US',Y['A_without_US'])]
for k,(l,d) in enumerate(rows):
    y=-k; lo,hi=d['null_2.5_97.5']; a.plot([lo,hi],[y,y],color='#7C93A6',lw=5,solid_capstyle='butt',label='Expected if patents followed authorship (95% range)' if k==0 else None); a.plot(d['observed_slope'],y,'D',color=C['low'],ms=5,label='Observed' if k==0 else None)
a.axvline(0,color='#6B6B6B',lw=.7); a.set_yticks([0,-1,-2,-3],[r[0] for r in rows]); a.set_ylim(-3.5,.5); a.set_xlim(-.8,.05); a.set_xlabel('Change in transformed retention, authorship to patents'); a.legend(loc='lower center',bbox_to_anchor=(.3,1.0),fontsize=7); save(f,'fig2',5.0)
# Fig 3
f,(a,b)=plt.subplots(1,2,figsize=(6.9,3.0),gridspec_kw=dict(wspace=.85)); e=R['H4a_event']['by_year']; k=sorted(map(int,e))
a.axhline(0,color='#6B6B6B',lw=.7); a.axvline(-.5,color='#6B6B6B',lw=.7,ls='--'); a.errorbar(k,[e[str(i)]['estimate'] for i in k],yerr=[1.96*e[str(i)]['se'] for i in k],fmt='o',color=C['US'],ms=4,capsize=2,lw=1); a.plot(-1,0,'o',mfc='white',mec=C['US'],ms=4)
a.set_xlabel('Years from the 2011 framework'); a.set_ylabel('Influenza minus other viruses\n(change in retention)'); a.set_xticks(range(-5,6)); panel_letter(a,'a',dx=-.3)
from scipy import stats
L=[('Main analysis',R['H4a'])]+[(n,R['H4a_robustness'][q]) for n,q in (('Without US and China','without_US_CN'),('Text-mined links','route_A'),('Follow-up of 3 years','followup_3'),('Follow-up of 7 years','followup_7'),('Domestic deposits only','domestic_deposits'),('Without zero cells','without_zero_cells'),('Country from submitter','missing_country_to_submitter'),('H5N1, H7N9 and H9N2 only','H5N1_H7N9_H9N2_only'),('With SARS-CoV-2','with_SARS_CoV_2'))]
b.axvline(0,color='#6B6B6B',lw=.7)
for i,(n,d) in enumerate(L):
    t=stats.t.ppf(.975,d['n_countries']-1)*d['se']; b.errorbar(d['estimate'],-i,xerr=t,fmt='o',color=C['low'] if i==0 else C['other'],ms=4,capsize=2,lw=1.1)
b.set_yticks([-i for i in range(len(L))],[f"{n} ({d['n_countries']})" for n,d in L]); b.set_ylim(-len(L)+.4,.6); b.set_xlabel('Difference in differences (95% CI)'); panel_letter(b,'b',dx=-1.0); save(f,'fig3')
# Fig 4
f,a=plt.subplots(figsize=(3.4,2.5)); c=P['cox']; a.axhline(1,color='#6B6B6B',lw=.7); a.plot(0,1,'o',mfc='white',mec=C['US'])
for q in range(1,5):
    z=c[f'quartile_{q}']; m,l,h=z['exp(coef)'],z['exp(coef) lower 95%'],z['exp(coef) upper 95%']; a.errorbar(q,m,yerr=[[m-l],[h-m]],fmt='o',color=C['US'],capsize=2.5,ms=4.5,lw=1.2)
a.set_yscale('log'); a.set_ylim(.6,5); a.minorticks_off(); a.set_yticks([.75,1,2,4],['0.75','1','2','4']); a.set_xticks(range(5),['None\n(reference)','Lowest\nquarter','2nd','3rd','Highest\nquarter']); a.set_xlabel('Public SARS-CoV-2 records per million people\nbefore December 2020'); a.set_ylabel('Hazard ratio, first COVID-19\nvaccination'); save(f,'fig4',3.6)
