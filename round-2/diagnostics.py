"""Additional questions identified after comparing household balances. Runs after model.py."""
import model as m
from pathlib import Path
import statistics as st,sys,itertools as it
m.out=Path(sys.argv[1]) if len(sys.argv)>1 else m.base/'results'
m.out.mkdir(exist_ok=True)
b=m.ref.copy()
# Same accounts. Treat a two-person household's 300 of housing costs as common to both.
a={**b,'house_per_client':450}
monthly=m.cost();min_net=m.threshold(a,'care_home',True,True)
fee=a['private_tax'];p=a['public_claim'];rate=p+fee*(1-p)
full=min_net*rate
save=m.save
variants=[]
for aid in [0,300,450,600]:
    r={**b,'house_per_client':aid}
    l=m.pair(r);o=m.pair(r,rent=False,needs=False)
    variants.append(dict(aid_each=aid,cash=l['cash'],rent_balance=l['conditional_balance'],owner_balance=o['conditional_balance'],minimum_net_both=max(m.threshold(r,'care_home',True,True),m.threshold(r,'care_home',False,False))))
save('equal_cost',variants)
print('equal:',variants[2], 'required rate, surplus ratio, tax at p, claim at tax',full/b['surplus'],min_net/4000,(full/4000-p)/(1-p),(full/4000-fee)/(1-fee))
for row in variants:
    assert abs(.25*row['rent_balance']+.75*row['owner_balance']-variants[2]['rent_balance'])<1e-6
# Additional analysis. Aggregate missing wage diagnostic. No assumptions about the
# recipients' employment by wealth rank, and no claim that the nonwage incomes persist.
wages=m.profiles[0]['wage']/12
s=[]
for frac,src in it.product([.5,.8,.9,1],m.profiles):
    runrate=frac*src['wage']/12
    need=((runrate+450)/.9)/rate
    s.append(dict(drop=frac,base=src['region'],lost=runrate,cash=1260,change_before_aid=1260-runrate,required_M_for_cash_replacement=need))
save('lost_wage',s)
# Old census classifications are based on households. We do not average the bands or assign population weights.
qs=[]
for i,annual in enumerate(m.obs['income_groups']):
    for ws in [.35,m.profiles[0]['wage']/m.profiles[0]['income'],.8]:
        for loss in [.8,.9,1.]:
            before=annual/12
            qs.append(dict(group_low_to_high=i+1,wage_fraction_scenario=ws,wage_drop=loss,current_income=before,cash_gain=1260-before*ws*loss,nonwage_held_constant=before*(1-ws*loss)+1260))
save('five_bands',qs)
# Show residual and purchase-cost effect for alternative common burdens and rent/need shocks.
y=[]
for key,d in [('benchmark',{}),('housing_increase',dict(monthly_combined_housing=1800)),('more_care',dict(care_fraction=.3)),('fiscal_hole',dict(legacy_gap=300)),('cheap25',dict(discount=.25)),('weak_surplus',dict(surplus=3000)),('net5000',dict(surplus=5000)),('tax_only_same_take',dict(public_claim=0,private_tax=.475)),('add_cost_100',dict(legacy_gap=100))]:
    z={**a,**d};hh=m.pair(z)
    y.append(dict(case=key,**hh,blocked=hh['conditional_balance']-2*z['house_per_client'],min_M=m.threshold(z,'care_home',True,True)))
save('alternative_stress',y)
a2=[]
for pp in [0,.25,.5]:
    pair=m.pair({**a,'public_claim':pp,'private_tax':(rate-pp)/(1-pp)}) if pp<=rate else None
    if pair:assert abs(pair['conditional_balance']-variants[2]['rent_balance'])<1e-6
for name,weight in [('equal',m.dist['people']),('old_proxy',m.dist['wealth']),('concentrated',[0,.10,.90])]:
    pr=m.account(a)['private'];cash=m.account(a)['cash']
    y=[cash+pr*q/v for q,v in zip(weight,m.dist['people'])]
    a2.append(dict(pattern=name,public=cash,lower=y[0],middle=y[1],upper=y[2],ratio=y[2]/y[0]))
save('alternative_ownership',a2)
print('ownership:',a2)
print('wages',s[6:9]);print('groups',[(i['group_low_to_high'],i['current_income'],i['cash_gain']) for i in qs if .56<i['wage_fraction_scenario']<.57 and i['wage_drop']==.9])
# If care costs vary while all households are in one of the two stated housing classes,
# compute the per-capita non-debt gap for 100 residents.
print('min per 100 people extra outlay post reserve',(-variants[2]['rent_balance'])*50)
# Control of votes despite individual caps. Illustrative, not inferred from provider shares.
for name,power in [('eight_independent',[.125]*8),('same_proxy_five',[.625,.125,.125,.125]),('same_provider_all',[1.])]:
    assert abs(sum(power)-1)<1e-7
    print(name,'max',max(power),'concentration',sum(v*v for v in power))
