"""Institutional stress tests. Python 3.11+, NumPy 2.x. No empirical calibration.
Run python simulate.py in a fresh copy. Costs and behavioral assumptions are explicit.
"""
from pathlib import Path
import os,csv,json,time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
ROOT=Path(__file__).resolve().parent
S=('base','elite','errors','stagnation','war','disaster','ai','oligarchy','lock','shared')
D=('O','R','A','B','C','F')
M=('output','bottom','fault','wealth10','power10','mobility','trust','capacity','tech','rent','delivered','corrected','amended','locked','joint','labor_share','delivery_loss','eff_dividend')
K,G,T=60,6,120
DEFAULT=dict(wealth_power=1.25,complexity=1.,dependence=.3,audit=.38,contract=.28,innovation=1.,backup=.7,repair=.34)
LIMIT=dict(wealth_power=(.55,2.1),complexity=(.25,2.5),dependence=(0.,1.),audit=(.1,.65),contract=(.05,.55),innovation=(0.,3.),backup=(.15,.95),repair=(.14,.60))
def experiments():
    rng=np.random.default_rng(81213)
    draws={k:a+(b-a)*(rng.permutation(32)+rng.random(32))/32 for k,(a,b) in LIMIT.items()}
    return [DEFAULT]+[{k:float(v[i]) for k,v in draws.items()} for i in range(32)]
def unit(x):return np.clip(x,0.,1.)
def norm(x):return x/x.sum(1,keepdims=True)
def top(x):return np.partition(x,-6,axis=1)[:,-6:].sum(1,keepdims=True)
def run(par,scenarios,n,seed,no_levers=False):
    # Common random numbers for each replication across all designs and scenarios.
    rng=np.random.default_rng(seed)
    si,ri,di=[i.ravel()[:,None] for i in np.meshgrid(scenarios,np.arange(n),np.arange(6),indexing='ij')]
    r=ri[:,0]; rows=len(r)
    r0=(di==1).astype(float);a=((di==2)|(di==5)).astype(float)
    b=((di==3)|(di==5)).astype(float);c=((di==4)|(di==5)).astype(float)
    if no_levers:r0*=0;a*=0;b*=0;c*=0
    fee=(.04*(a+r0)+.025*b+.065*c)*par['complexity']
    def rand(d):return rng.random((n,d))[r]
    def gauss(d):return rng.standard_normal((n,d))[r]
    def col(v):return np.full((rows,1),v,dtype=float)
    W=norm(np.exp(gauss(K)*.95))*K;P=np.full_like(W,1/K);L=gauss(K)*.5
    cap=col(.67);trust=col(.65);tech=col(1.);x=col(.22)
    locked=col(0.).astype(bool);amended=col(0.);mob=col(0.)
    E=np.zeros((rows,G),bool)
    history=[];traj=[];gapmax=0.
    for t in range(T):
        elite=(si==1)&(t>=40)
        series=(si==2)&(40<=t<52)
        stagn=(si==3)&(40<=t<100)
        war=(si==4)&(40<=t<55)
        local=(si==5)&(40<=t<50)
        ai=(si==6)*np.clip((t-39)/24.,0.,1.)
        common=(si==9)&(40<=t<56)
        if t==40:
            hi=W>=np.sort(W,axis=1)[:,-6:-5]
            concentrated=W.sum(1,keepdims=True)*(.85*norm(W*hi)+.15*norm(W*(~hi)))
            W=np.where(si==7,concentrated,W)
            locked=si==8
            cap=np.maximum(.05,cap-.20*war)
        # Accumulated influence, distinct from the legal franchise.
        ws=norm(W);shape=par['wealth_power']+.75*elite+.32*ai
        msg=norm(np.maximum(ws,1e-12)**shape)
        P=.78*P+.22*(.50*msg+.30/K+.20*norm(np.exp(.65*gauss(K))))
        H=top(P)
        dep=par['dependence']+(1-par['dependence'])*common
        same=rand(1)<dep
        blind=(rand(1)<(.08+.50*x+.23*elite))|common
        ordinary=par['repair']*cap*(1-.68*x)*(1-.80*blind)
        parallel=par['audit']*(.4+.6*cap)
        # R audits every round in the original chain. A reviews every third round.
        extraR=r0*parallel*(1-.68*x)*(1-.80*blind)
        extraA=a*(t%3==0)*unit(2.25*parallel)*(1-.50*H)*(1-.80*(same&blind))
        q=unit(1-(1-ordinary)*(1-extraR)*(1-extraA))
        petition=unit(.12+.42*trust+.24*E.mean(1,keepdims=True))
        concurrence=unit(q*(1-.72*H))
        change=locked&(rand(1)<petition)&(rand(1)<concurrence)
        amended=np.maximum(amended,change);locked=locked&(~change)
        qeff=q*(1-.93*locked)
        # Replicator with exploration. x is a rent-seeking strategy frequency.
        advantage=.70*H+.12*elite+.09*ai-.16-.54*qeff-.09*trust-.22*x
        x=unit(x+.42*x*(1-x)*advantage+.008*(.5-x))
        rent=.65*x*H
        neigh=np.roll(E,1,axis=1)*.5+np.roll(E,-1,axis=1)*.5
        arrival=unit(.018+.10*x+.05*(1-cap)+.10*neigh+.12*war)
        regional=local & (np.arange(G)<2)
        pending=E|(rand(G)<arrival)|series|regional|common
        fix=pending & (rand(G)<qeff)
        E=pending&(~fix)
        # Backup requires an available neighbor, and does not resolve the fault.
        free=(~np.roll(E,1,axis=1))|(~np.roll(E,-1,axis=1))
        back=E&free&(rand(G)<c*par['backup']*cap*(1-.9*(same&blind)))
        bad=E&(~back)
        miss=bad.mean(1,keepdims=True);err=E.mean(1,keepdims=True)
        alpha=.36+.46*ai;f=b*par['contract']
        diverted=unit(.50*x+.28*H+.16*dep)
        L=.92*L+.22*gauss(K)+.018*np.log(ws*K+.01)
        ls=norm(np.exp(np.clip(L,-4.,4.)))
        capital=(1-f)*ws+f*((1-diverted)/K+diverted*P)
        gross=tech*(.62+.23*cap+.15*trust)*(1-.35*war-.12*local-.09*stagn)*(1-.18*miss)
        pre=K*gross*((1-alpha)*ls+alpha*capital)
        budget=.24*K*gross
        disposable=.76*pre+P*(budget*rent)
        service=budget*(1-rent)*(1-fee)
        per_unit=service*(1-.75*bad)/K
        access=disposable+np.repeat(per_unit,K//G,axis=1)
        loss=service*.75*miss;overhead=budget*(1-rent)*fee
        gapmax=max(gapmax,float(np.abs(access.sum(1,keepdims=True)+overhead+loss-K*gross).max()))
        low=np.partition(access,11,axis=1)[:,:12].mean(1,keepdims=True)
        delivered=service*(1-.75*miss)/budget
        W=(.955-.012*war)*W+.13*disposable
        if (t+1)%20==0:W=.9*W+.1*W.mean(1,keepdims=True)
        ordering=np.argsort(np.argsort(W,axis=1),axis=1)<12
        history.append(ordering)
        if t>=20:mob=(history.pop(0)&(~ordering)).sum(1,keepdims=True)/12
        trust=unit(.90*trust+.10*unit(.25+.48*delivered+.24*low/gross-.27*x-.18*miss))
        cap=unit(.92*cap+.08*unit(.28+.35*delivered+.29*trust-.21*err-.16*war))
        growth=(.004+.006*ai)*(.55+.45*cap)*(1-par['innovation']*f*alpha)
        tech=tech*(1+growth*(~stagn))
        vals=np.concatenate([gross,low,err,top(norm(W)),H,mob,trust,cap,tech,rent,delivered,
                fix.sum(1,keepdims=True)/np.maximum(1,pending.sum(1,keepdims=True)),
                amended,locked.astype(float),(bad.sum(1,keepdims=True)>=4).astype(float),
                1-alpha,miss,f*(1-diverted)*alpha],axis=1)
        if not (np.isfinite(vals).all() and W.min()>0 and abs(P.sum(1)-1).max()<1e-10):raise ValueError(t)
        traj.append(vals)
    cube=np.array(traj).reshape(T,len(scenarios),n,6,len(M))
    assert gapmax<1e-9 and np.allclose(cube[:40],cube[:40,:1])
    if no_levers:assert np.allclose(cube,cube[:,:,:,:1])
    return cube,gapmax
def asrows(cube,k,scenarios):
    for period,segment in [('post',cube[40:]),('tail',cube[-20:])]:
        avg=segment.mean(0)
        for i,s in enumerate(scenarios):
            for r,arr in enumerate(avg[i]):
                for d,row in enumerate(arr):
                    yield [k,period,S[s],r,D[d],*[round(float(v),9) for v in row]]
def operation(k):
    indices=list(range(len(S))) if k==0 else [0,1,5,6,9]
    cube,gap=run(experiments()[k],indices,80 if k==0 else 12,420701 if k==0 else 11377)
    if k==0:
        with open(ROOT/'trajectory.csv','w',encoding='utf8',newline='') as out:
            w=csv.writer(out);w.writerow(['period','scenario','design',*M])
            for t,q in enumerate(cube.mean(2)):
                for i,ar in enumerate(q):
                    for d,row in enumerate(ar):w.writerow([t,S[i],D[d],*[round(float(v),9) for v in row]])
    return list(asrows(cube,k,indices)),gap
def main():
    start=time.time()
    (ROOT/'parameters.json').write_text(json.dumps({'default':DEFAULT,'ranges':LIMIT,'draws':experiments()},indent=2),encoding='utf8')
    test1,g1=run(DEFAULT,[0,5,8],3,192,True)
    test2,g2=run(DEFAULT,[0,5,8],3,192,True)
    assert np.array_equal(test1,test2)
    print('neutrality and reproducibility OK',flush=True)
    maxgap=0
    with open(ROOT/'runs.csv','w',encoding='utf8',newline='') as out:
        w=csv.writer(out);w.writerow(['grid','period','scenario','rep','design',*M])
        with ProcessPoolExecutor(max_workers=min(os.cpu_count() or 1,6)) as pool:
            for k,(rs,gap) in enumerate(pool.map(operation,range(33))):
                w.writerows(rs);maxgap=max(gap,maxgap)
    print('max resource identity deviation',maxgap,'elapsed',time.time()-start)
if __name__=='__main__':main()
