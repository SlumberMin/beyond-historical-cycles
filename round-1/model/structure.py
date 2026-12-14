"""v0.3 exploratory structural variants AFTER main analysis. No changes to simulate.py.
All replace one specified feature in memory except 'simple' (a deliberately favorable comparison).
"""
from pathlib import Path
import numpy as np, pandas as pd, inspect
import simulate as m
root=Path(__file__).resolve().parent
def test(s,subs):
    src=inspect.getsource(m.run)
    for a,b in subs:
        assert src.count(a)==1
        src=src.replace(a,b)
    ns=vars(m).copy()
    exec(src,ns)
    return ns['run'](m.DEFAULT,[s],80,420701)[0][:,0,:,:,:]
cases=[
    ('fixed',7,[]),
    ('no_equalization',7,[('if (t+1)%20==0:', 'if False:')]),
    ('unequal_saving',7,[('+.13*disposable','+np.where(ws>1/K,.24,.07)*disposable')]),
    ('no_legal_path',8,[('change=locked&','change=False&locked&')]),
    ('absolute_floor',3,[('.24*low/gross','.24*low/np.maximum(gross,1.35)')]),
    ('absolute_floor',0,[('.24*low/gross','.24*low/np.maximum(gross,1.35)')]),
    ('simple',6,[('+.025*b','+.01*b'),('diverted=unit(.50*x+.28*H+.16*dep)','diverted=unit(.50*x+.28*H+.16*dep)*0.5')]),
    ('fixed',6,[]),
    ('positive_incentive',6,[('1-par[\'innovation\']*f*alpha','1+.5*f*alpha')]),
    ('joint_dependency',9,[('back=E&free&','back=E&free&(~common)&')]),
]
rows=[]
for name,s,subs in cases:
    y=test(s,subs)
    for win,part in [('post',y[40:]),('tail',y[100:]),('last',y[-1:]),('acute',y[40:56])]:
        for k,d in enumerate(m.D):
            a=part[:,:,k,:].mean(0)
            rows.append([name,m.S[s],d,win,*a.mean(0)])
d=pd.DataFrame(rows,columns=['variant','scenario','design','window',*m.M])
d.to_csv(root/'structure.csv',encoding='utf-8-sig',index=False,float_format='%.9f')
print(d.query("(scenario=='oligarchy' and window=='last' and design in ['O','B']) or (scenario=='ai' and window=='post' and design in ['O','B']) or (variant=='absolute_floor' and window=='post' and design=='O')")[['variant','scenario','design','bottom','wealth10','power10','trust','output']].round(5).to_string(index=False))
