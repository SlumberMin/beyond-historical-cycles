"""Second round. Python standard library. All counterfactuals are scenarios, not forecasts.
python model.py [output_directory]   No downloads, no editing the input tables.
"""
from pathlib import Path
import itertools as it,sys,math,json,csv,statistics as st
base=Path(__file__).resolve().parent
def read(name):
    with (base/name).open(encoding='utf-8-sig') as fh:
        return [{k:(v if k in ('url','region') else int(v)) for k,v in r.items()} for r in csv.DictReader(fh)]
inputs=json.loads((base/'inputs.json').read_text('utf8'))
obs=inputs['observed_2025'];ref=inputs['scenario'];dist=inputs['proxy_2015']
pan=read('nbs.csv');profiles=read('profiles.csv');ak=read('alaska.csv')
def rowval(v):return round(v,8) if isinstance(v,float) else v
def save(name,data):
    assert data
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader()
        for d in data:w.writerow({k:rowval(v) for k,v in d.items()})
reduce_cost=('food','clothes','goods','travel','other')
def cost(prof=profiles[0],cut=.5):
    return (sum(prof[j] for j in reduce_cost)*(1-cut)+prof['health']+prof['culture'])/12
def calibrate():
    assert [r['year'] for r in pan]==list(range(2017,2027)) and [r['months'] for r in pan]==[12]*9+[9]
    for row in pan+profiles:
        assert abs(row['income']-sum(row[c] for c in ('wage','business','property','transfer')))<=2
        assert abs(row['expense']-sum(row[c] for c in (*reduce_cost,'housing','culture','health')))<=2
    assert all(profiles[0][k]==pan[-2][k] for k in profiles[0] if k!='region')
    results=[];summary=[]
    for num,den in [('wage','income'),('expense','income'),('urban_expense','urban_income'),('rural_expense','rural_income')]:
        fit=st.mean(row[num]/row[den] for row in pan[:6])
        a=[];b=[]
        for i in range(6,9):
            r=pan[i];pred=fit*r[den];naive=pan[i-1][num]/pan[i-1][den]*r[den]
            a.append(abs(pred/r[num]-1));b.append(abs(naive/r[num]-1))
            results.append(dict(metric=num,year=r['year'],empirical_ratio=fit,observed_income=r[den],actual=r[num],fit=pred,abs_pct_error=100*a[-1],prev=naive,prev_abs_pct_error=100*b[-1]))
        summary.append(dict(metric=num,ratio=fit,mape_pct=100*st.mean(a),previous_ratio_mape_pct=100*st.mean(b)))
    save('heldout',results);save('fit',summary)
    # A check on the 2025 basket, fixing the 2025 nonhousing expenditure level.
    baskets=[]
    for r in pan[:9]+profiles[1:]:
        nonhouse=cost(r,0)
        factor=cost(r,.5)/nonhouse
        fixed=cost(profiles[0],0)*factor
        baskets.append(dict(vintage=r.get('year',r.get('region')),base_ex_housing=nonhouse,discounted=cost(r,.5),same_2025_scale=fixed,discount_ratio=1-factor))
    save('baskets',baskets)
    P=obs['population'];total=12*P
    anchors=[dict(item=k,annual_100m=v,per_person_month=v*1e8/total) for k,v in obs.items() if k.endswith('_100m')]
    anchors+=[dict(item='all_1000',annual_100m=total*1000/1e8,per_person_month=1000)]
    for v in (2000,3000,4000,5000,6000):
        anchors.append(dict(item='hypothetical_net_'+str(v),annual_100m=total*v/1e8,per_person_month=v))
    save('scale',anchors)
    return summary
# All policies use the same net surplus. Public stake is a cash flow claim, not a vote.
plans=('tax_only','all_cash','care','care_home')
def account(r,plan='care_home'):
    M=r['surplus'];pub=r['public_claim'] if plan!='tax_only' else 0
    A=M*pub;tax=(M-A)*r['private_tax'];private=(M-A)-tax
    net=A+tax-r['legacy_gap'];buffer=max(0,net)*r['buffer'];fund=net-buffer
    charge=r['care_per_client']*r['care_fraction'] if plan in ('care','care_home') else 0.
    aid=r['house_fraction']*r['house_per_client'] if plan=='care_home' else 0.
    cash=max(0,fund-charge-aid);gap=max(0,charge+aid-fund)
    assert abs(private+cash+aid+charge+buffer+r['legacy_gap']-gap-M)<1e-6
    return dict(claim=A,tax=tax,private=private,reserve=buffer,care_budget=charge,housing_budget=aid,cash=cash,public_gap=gap)
def pair(r,plan='care_home',rent=True,needs=True,appeal=False,nonhouse=None):
    a=account(r,plan);n=r['household_size'];other=n*(cost(cut=r['discount']) if nonhouse is None else nonhouse)
    housing=r['monthly_combined_housing'] if rent else 300.
    support=n*r['house_per_client'] if (rent and plan=='care_home' and not appeal) else 0.
    care=r['care_per_client'] if needs and plan in ('tax_only','all_cash') else 0.
    balance=n*a['cash']+support-housing-other-care
    # If promised benefits cannot be financed this is only a conditional balance.
    return dict(**a,household_cash=n*a['cash'],aid_received=support,nonhousing=other,personal_home=housing,personal_care=care,conditional_balance=balance,passes_both=int(balance>=-1e-8 and a['public_gap']<1e-8))
def threshold(r,plan,rent,needs):
    zero=pair({**r,'surplus':0},plan,rent,needs)
    minimum_cash=max(0,-zero['conditional_balance']/r['household_size'])
    share=r['public_claim'] if plan!='tax_only' else 0.
    rate=share+(1-share)*r['private_tax']
    return ((zero['care_budget']+zero['housing_budget']+minimum_cash)/(1-r['buffer'])+r['legacy_gap'])/rate
def simulate():
    rows=[]
    for plan,rent,needs in it.product(plans,(True,False),(True,False)):
        minimum=threshold(ref,plan,rent,needs)
        assert pair({**ref,'surplus':minimum},plan,rent,needs)['passes_both']==1
        rows.append(dict(plan=plan,rent=int(rent),needs=int(needs),**pair(ref,plan,rent,needs),minimum_net=minimum))
    save('plans',rows)
    tests={'reference':{},'no_cheap_goods':{'discount':0},'less_cheap':{'discount':.25},'cheaper_less_profit':{'discount':.5,'surplus':3000},'revenue_hole':{'legacy_gap':300},'housing_rises':{'monthly_combined_housing':1800},'more_renters':{'house_fraction':.4},'more_care':{'care_fraction':.3},'aid_blocked':{},'care_and_housing_crisis':{'surplus':2000,'care_fraction':.3,'house_fraction':.4,'legacy_gap':300}}
    stests=[dict(case=k,**pair({**ref,**p},appeal=k=='aid_blocked')) for k,p in tests.items()]
    for p in profiles[1:]:
        stests.append(dict(case=p['region']+'_basket',**pair(ref,nonhouse=cost(p))))
    save('stress',stests)
    grid=dict(surplus=[2000,3000,4000,5000,6000],public_claim=[0,.25,.5],private_tax=[.15,.3,.45],legacy_gap=[0,300],discount=[0,.25,.5],monthly_combined_housing=[1200,1800,2400],house_fraction=[.1,.25,.4],care_fraction=[.1,.2,.3])
    sample=[];stats=[]
    for combination in it.product(*grid.values()):
        r=dict(zip(grid,combination))
        for plan in plans:
            y=pair({**ref,**r},plan)
            sample.append(dict(plan=plan,**r,**{k:y[k] for k in ('cash','public_gap','conditional_balance','passes_both')}))
    save('grid',sample)
    for p in plans:
        for m in [0]+grid['surplus']:
            v=[t for t in sample if t['plan']==p and (not m or t['surplus']==m)]
            stats.append(dict(plan=p,net=m or 'all',cases=len(v),pass_both=sum(t['passes_both'] for t in v),fund_gap=sum(t['public_gap']>1e-8 for t in v)))
    save('grid_summary',stats)
    return rows,stests,stats
def wealth():
    rows=[]
    for label,w in [('old_proxy',dist['wealth']),('equal',dist['people']),('concentrated',[0,.10,.90])]:
        for plan in plans:
            bill=account(ref,plan)
            y=[bill['cash']+bill['private']*a/b for a,b in zip(w,dist['people'])]
            tot=sum(u*v for u,v in zip(dist['people'],y))
            assert abs(tot-bill['cash']-bill['private'])<1e-8
            rows.append(dict(pattern=label,plan=plan,low=y[0],middle=y[1],top=y[2],ratio_top_to_low=y[2]/y[0],top_cash_share=y[2]*.1/tot))
    save('cash_ownership',rows)
    return rows
def replay():
    target=st.mean(v['usd_reported'] for v in ak[:5]);rows=[]
    assert len(ak)==11 and ak[5]['year']==2020
    for series in ('reported','less_energy','reported_over_baseline_3_year_slump'):
        B=0;total=0;paid=0
        for v in ak[5:]:
            t=v['year'];m=v['usd_reported']
            if series=='less_energy':m-={2022:662.19,2024:298.17}.get(t,0)
            if series.endswith('slump') and t>=2023:m=target*.5
            prior=B;total+=m;draw=min(target,m+prior);B=m+prior-draw;paid+=draw
            assert B>=0 and abs(total-paid-B)<1e-8
            rows.append(dict(series=series,year=t,target=target,input=m,prior=prior,paid=draw,shortfall=target-draw,closing=B))
    save('replay',rows)
    return rows
def control():
    # Synthetic examples. Keys indicate who can unilaterally stop each provider.
    designs={'shared_gate':[['A','X'],['B','X'],['C','X'],['D','X']],
             'two_parents':[['A'],['A'],['B'],['B']],
             'separate':[['A'],['B'],['C'],['D']]}
    outrows=[]
    for name,ops in designs.items():
        for controller in sorted(set().union(*[set(v) for v in ops])):
            loss=sum(controller in group for group in ops)/len(ops)
            outrows.append(dict(design=name,controller=controller,lost_if_unavailable=loss,available=1-loss))
    save('control',outrows)
    return outrows
def main():
    out.mkdir(exist_ok=True)
    a=calibrate();r,d,g=simulate();w=wealth();p=replay();c=control()
    print('FIT',[(z['metric'],*(round(val,4) for val in list(z.values())[1:])) for z in a])
    print('PLANS',[(z['plan'],z['rent'],z['needs'],round(z['cash'],1),round(z['conditional_balance'],2),round(z['minimum_net'],2)) for z in r])
    print('STRESS',[(z['case'],round(z['conditional_balance'],2),round(z['public_gap'],1)) for z in d])
    print('GRID', [z for z in g if z['net']=='all'])
    print('OWNERS',[(i['plan'],i['low'],i['middle'],i['top'],round(i['ratio_top_to_low'],2)) for i in w[:4]])
    print('REPLAY',[(i['year'],round(i['paid'],2),round(i['closing'],2)) for i in p])
    print('All identities passed.')
if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else base/'results'
    main()
