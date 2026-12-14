"""Post hoc check using published long-term care expenditure and service ceilings.
All money in CNY. No use of observed eligibility to predict unmet need."""
import model as m
from pathlib import Path
import sys,json,math
m.out=Path(sys.argv[1]) if len(sys.argv)>1 else m.base/'results'
m.out.mkdir(exist_ok=True)
i=json.loads((m.base/'care_inputs.json').read_text('utf8'))
national=i['national_LTC_2025'];hz=i['hangzhou_2025']
cost=national['annual_expense_100m']*1e4/national['enrolled_10000']/12
q= {**m.ref,'house_per_client':450}
x=m.pair(q)
m.save('care_scale',[dict(rough_monthly_spend_per_enrollee=cost,
     simulated_monthly_pool_per_resident=x['care_budget'],scope_ratio_only=x['care_budget']/cost)])
rows=[]
for h in hz['hours_ceilings']:
    price=hz['hourly']*h
    for prof in m.profiles:
        nonhouse=m.cost(prof)
        for rate in [.05,.10,.15,.20,.25,.30]:
            a={**q,'care_fraction':rate,'care_per_client':price}
            r=m.pair(a,nonhouse=nonhouse)
            left_if_all_else_paid=(r['claim']+r['tax']-r['reserve']-r['housing_budget']
                               -nonhouse-(r['personal_home']-r['aid_received'])/2)
            threshold=left_if_all_else_paid/price
            assert abs((threshold-rate)*price*2 - r['conditional_balance'] +2*r['public_gap'])<1e-6
            rows.append(dict(region=prof['region'],assumed_hours_used=h,cost_per_recipient=price,
                monthly_share=rate,pool_per_resident=r['care_budget'],equal_cash=r['cash'],
                household_balance=r['conditional_balance'],lost_care_if_self_paid=r['conditional_balance']-price,
                share_at_zero_balance=threshold,public_gap=r['public_gap']))
            if prof['region']=='national' and h==25 and rate==.20:assert r==x
m.save('care_sensitivity',rows)
print('Annual aggregate / enrollee / 12',cost,'(benchmark only)')
for row in rows:
    if row['monthly_share'] in (.10,.20):print(row['region'],row['assumed_hours_used'],row['monthly_share'],round(row['household_balance'],2),row['share_at_zero_balance'])
