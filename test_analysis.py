from analysis import *
def rec(c,y,cy=None,col=''): return {'iso':c,'year':y,'cyear':cy,'collection':col,'release':f'{y}-06-01'}
def oa(y,*cs): return {'year':y,'authors':[{'pos':'first','countries':[c]} for c in cs]}
R={**{f'a{i}':rec('BR',2010) for i in range(5)},**{f'u{i}':rec('US',2010) for i in range(5)}}
def g(cells): return {(x['country'],x['year']):x['ratio'] for x in cells}
def test_proportional():
    assert g(authorship_cells(R,{('p','a0')},{'p':oa(2012,'BR','US')}))=={('BR',2010):1.0,('US',2010):1.0}
def test_followup_window():
    assert authorship_cells(R,{('p','a0')},{'p':oa(2016,'BR')})==[] and authorship_cells(R,{('p','a0')},{'p':oa(2015,'BR')})
def test_incomplete_cohort_dropped():
    S={f'a{i}':rec('BR',2022) for i in range(5)}; assert authorship_cells(S,{('p','a0')},{'p':oa(2023,'BR')})==[]
def test_cutoff():
    assert set(eligible({'x':rec('BR',2025,2024),'y':rec('BR',2025,2025),'z':rec('BR',2025),'w':rec(None,2010)}))=={'x'}
def test_patents():
    c=patent_cells(R,{('p','a0')},[('p','1','frontonly')],{'1':['US']},{'1':2018}); assert g(c)=={('BR',2010):0.0,('US',2010):2.0}
    assert patent_cells(R,{('p','a0')},[('p','1','frontonly')],{'1':['US']},{'1':2021})==[]
def test_ext():
    assert ext_share(R,{('p','a0')},{'p':oa(2012,'US')},'v')[0]['ext_share']==1.0
