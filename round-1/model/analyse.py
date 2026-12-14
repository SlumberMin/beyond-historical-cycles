"""Create readable tables. Post-hoc diagnostic checks are separate from locked simulate.py."""
from pathlib import Path
import numpy as np, pandas as pd
import simulate as m
root=Path(__file__).resolve().parent
data=pd.read_csv(root/'runs.csv')
def save(obj,name):
    obj.to_csv(root/(name+'.csv'),encoding='utf-8-sig',float_format='%.9f')
assert len(data)==32640 and not data.duplicated(['grid','period','scenario','rep','design']).any()
assert data.notna().all().all()
cols=list(m.M)
main=data.query('grid == 0')
means=main.groupby(['period','scenario','design'])[cols].mean()
save(means,'means')
def compare(a,b):
    df=data.set_index(['design','grid','period','scenario','rep'])[cols]
    ab=df.loc[a]-df.loc[b]
    grouped=ab.loc[0].groupby(level=['period','scenario'])
    d=grouped.mean().stack().rename('delta').to_frame()
    d['mcse']=grouped.sem().stack()
    g=ab.loc[1:].groupby(level=['grid','period','scenario']).mean().stack().rename('avg').reset_index()
    g.columns=['grid','period','scenario','metric','avg']
    f=g.groupby(['period','scenario','metric']).avg.agg(n_up=lambda x:(x>1e-8).sum(),n_down=lambda x:(x< -1e-8).sum(),min='min',median='median',max='max')
    d.index.names=f.index.names
    return d,f,g
pairs=[(a,b) for i,a in enumerate(m.D) for b in m.D[:i]]
z=[compare(*p) for p in pairs]
for j,file in enumerate(['paired','ranges','sensitivity']):
    out=pd.concat([item[j] for item in z],keys=['-'.join(p) for p in pairs],names=['pair'])
    if j==2:out=out.droplevel(1).reset_index().set_index(['pair','grid','period','scenario','metric'])
    save(out,file)
proxy=main.set_index(['period','design','rep','scenario'])[cols].unstack()
rel=(proxy.T.groupby(level='scenario').apply(lambda v:v.droplevel(1)-proxy.xs('base',axis=1,level=1).T))
summary=rel.T.groupby(level=['period','design']).mean().T
summary.index.names=['scenario','metric']
save(summary.stack(['period','design']).rename('delta').to_frame(),'shock_minus_base')
tr=pd.read_csv(root/'trajectory.csv').set_index(['scenario','design','period']).sort_index()
events=[]
for s in ('base','errors','disaster','shared','elite','lock','oligarchy','war','ai','stagnation'):
    for d in m.D:
        p=tr.loc[(s,d)].sort_index()
        events.append((s,d,p.loc[40:49,'delivery_loss'].mean(),p.loc[40:55,'delivered'].mean(),p.loc[40:55,'joint'].mean(),p.loc[40:55,'fault'].mean(),p.loc[55,'amended'],p.loc[119,'amended'],p.loc[119,'wealth10'],p.loc[119,'power10']))
events=pd.DataFrame(events,columns=['scenario','design','miss40_49','net40_55','joint40_55','fault40_55','amend55','amend119','w119','p119']).set_index(['scenario','design'])
save(events,'events')
# Secondary one-factor experiments decided AFTER looking at the first run. Do not mix with Latin hypercube designs.
one=[]
for key,v,s,a,b in [('innovation',0,6,'B','O'),('innovation',3,6,'B','O'),('complexity',.25,5,'C','O'),('complexity',2.5,5,'C','O'),('dependence',0,1,'A','R'),('dependence',1,1,'A','R')]:
    cube,err=m.run({**m.DEFAULT,key:v},[s],80,420701)
    delta=cube[40:,0,:,m.D.index(a),:]-cube[40:,0,:,m.D.index(b),:]
    delta=delta.mean(0)
    for j,k in enumerate(cols):one.append([key,v,m.S[s],a+'-'+b,k,delta[:,j].mean(),delta[:,j].std(ddof=1)/np.sqrt(len(delta))])
one=pd.DataFrame(one,columns=['param','value','scenario','pair','metric','delta','mcse'])
save(one.set_index(['param','value','scenario','pair','metric']),'one_factor')
# Diagnose the review schedule effect with the same across-period average raw review intensity,
# keeping fees fixed, removing the periodic review peak. Mechanism, not alternate main estimate.
import inspect,hashlib
text=inspect.getsource(m.run)
assert text.count('a*(t%3==0)*unit(2.25*parallel)')==1
patched=text.replace('a*(t%3==0)*unit(2.25*parallel)','a*unit(.75*parallel)')
ns=vars(m).copy();exec(patched,ns)
cube,err=ns['run'](m.DEFAULT,[0,1,9],80,420701)
rows=[]
for j,s in enumerate(['base','elite','shared']):
    for i,k in enumerate(cols):
        y=(cube[40:,j,:,2,i]-cube[40:,j,:,1,i]).mean(0)
        rows.append([s,k,y.mean(),y.std(ddof=1)/np.sqrt(len(y))])
save(pd.DataFrame(rows,columns=['scenario','metric','Aeven_minus_R','mcse']).set_index(['scenario','metric']),'schedule')
print('Checked row counts. Main + sensitivity replications',len(data)//2,'secondary parameter sets 6 + alternate schedule.')
