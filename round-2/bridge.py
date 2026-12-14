"""Partial recalibration of the original six-group model. Original script stays unchanged.
Run with NumPy 2.3.5. Only the wealth distribution at a given instant is matched.
"""
import inspect,sys,csv,json
import numpy as np
from pathlib import Path
import v1_frozen as orig
here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/'results'
out.mkdir(exist_ok=True)
target=json.loads((here/'inputs.json').read_text('utf8'))['proxy_2015']
def calibrate(W):
    # Rank preserving, plus/minus 5 percent linear spread around each band mean.
    K=W.shape[1];n=np.rint(np.array(target['people'])*K).astype(int)
    weights=np.hstack([np.linspace(.95,1.05,count)*s/count for count,s in zip(n,target['wealth'])])
    assert n.sum()==K and abs(weights.sum()-1)<1e-10 and np.all(np.diff(weights)>0)
    for i,q in enumerate(target['wealth']):
        assert abs(weights[n[:i].sum():n[:i+1].sum()].sum()-q)<1e-12
    ranks=np.argsort(np.argsort(W,axis=1),axis=1)
    return weights[ranks]*W.sum(1,keepdims=True)
def model(mode,rate):
    original=inspect.getsource(orig.run)
    def swap(s,a,b):
        assert s.count(a)==1
        return s.replace(a,b)
    s=original
    if mode=='start':s=swap(s,';P=np.full_like(W',';W=calibrate(W);P=np.full_like(W')
    if mode=='onset':s=swap(s,'            hi=W>=','            W=calibrate(W)\n            hi=W>=')
    s=swap(s,'alpha=.36+.46*ai','alpha=.36+('+str(rate)+'-.36)*ai')
    if mode=='onset_unequal':
        s=swap(s,'            hi=W>=','            W=calibrate(W)\n            hi=W>=')
        s=swap(s,'+.13*disposable','+(.13 if t<40 else np.where(ws>1/K,.24,.07))*disposable')
    ns=vars(orig).copy();ns['calibrate']=calibrate
    exec(s,ns)
    return ns['run'](orig.DEFAULT,[0,6],80,420701)[0]
rows=[]
for mode in ('unadjusted','start','onset','onset_unequal'):
    for capital in (.82,.95):
        ar=model(mode,capital)
        assert np.allclose(ar[:40,0],ar[:40,1])
        for j,d in enumerate(orig.D):
            for k in [0,39,40,63,99,119]:
                a=ar[k,1,:,j,:]
                rows.append(dict(init=mode,capital_end=capital,design=d,period=k,**{metric:round(a[:,orig.M.index(metric)].mean(),9) for metric in ('wealth10','power10','bottom','output','labor_share')}))
with (out/'v1_bridge.csv').open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
for x in rows:
    if x['design']=='O' and x['period'] in [39,119]:print(x['init'],x['capital_end'],x['period'],x['wealth10'],x['power10'])
print('All three wealth shares matched before updating. Gross spending ratios are not GDP shares.')
