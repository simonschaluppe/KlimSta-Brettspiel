"""Descriptive extensions for the primary condition. Run in study_1."""
from pathlib import Path
import numpy as np
import pandas as pd

V=Path('visual_data')
policies=['budget_check','decarbonizer','random','insulator','electrician','people_pleaser']
names=['Screened carbon','Carbon','Random','Protection','Grid','Satisfaction']
short=['Screened','Carbon','Random','Protection','Grid','Satisfaction']
groups={'Dämmung':'Insulation','Fenster':'Windows','Lüftung':'Ventilation','Abgabe':'Heat emitters',
        '*Zufriedenheit':'Satisfaction','Dachnutzung':'Roof use','*Flexibilität':'Flexibility',
        'Wärmeerzeugung':'Heat supply','*Effizienz':'Efficiency'}
def dataset():
    cards=pd.read_csv('Table_S1.csv').set_index('id')
    cards['category']=cards.slot.map(groups)
    assert cards.category.notna().all()
    raw=pd.read_csv('results/starts.csv.gz')
    a=raw[(raw['mode']=='cooperative') & raw.p.eq(.05)].merge(
        pd.read_csv(V/'paths.csv.gz'),on=['policy','seed','score_to_stop'],validate='one_to_one')
    assert len(a)==60000 and a.complete.eq(a.completed).all()
    a['score']=a.score_to_stop.where(a.complete==1)
    a['target']=a.score.lt(300)
    rounds=np.frombuffer(''.join(a.card_rounds.str[1:]).encode(),dtype=np.uint8).reshape((len(a),56))-48
    assert (rounds>0).sum(axis=1).tolist()==a.buys.tolist() and rounds.max()==4
    return cards,a,pd.DataFrame(rounds,columns=cards.index)
def save(df,name):
    df.to_csv(V/(name+'.csv'),index=False,float_format='%.6f')
def generate():
    cards,a,rounds=dataset()
    opp=pd.read_csv(V/'opportunities.csv').set_index(['policy','id']).legal_purchase_steps
    stats=[];cats=[];profiles=[];deals=[];percentiles=[]
    for policy in policies:
        g=a[a.policy==policy]
        done=g.complete.eq(1)
        assert len(g)==10000
        r=rounds.loc[g.index]
        for c in r:
            any_play=r[c].gt(0)
            n=any_play.sum()
            legal=opp.get((policy,c),0)
            assert n<=legal
            with_card=g.score[any_play].dropna()
            without=g.score[~any_play].dropna()
            stats.append(dict(policy=policy,id=c,starts=len(g),played=n,completed=done.sum(),
                 finished_with=len(with_card),finished_without=len(without),legal_steps=legal,
                 choice_rate=n/legal if legal else np.nan,occurrence=n/len(g),
                 occurrence_finished=len(with_card)/done.sum(),vp_lift=without.mean()-with_card.mean(),
                 mean_round=r.loc[any_play,c].mean(),**{f'round{i}':r[c].eq(i).sum() for i in range(1,5)},
                 **{f'enrichment_{q}':any_play[g.score.le(g.score.quantile(q/100))].mean()/any_play[done].mean()
                    if len(with_card) else np.nan for q in (1,5,10)}))
        for cat in groups.values():
            nr=r.loc[:,cards.category.eq(cat)].gt(0).sum(axis=1)
            cats.append(dict(policy=policy,category=cat,any_pct=100*nr.gt(0).mean(),purchases=nr.sum(),share=nr.sum()/g.buys.sum()))
        for i in range(1,5):
            stop=(g['budget'+str(i)]<0)
            profiles.append(dict(policy=policy,round=i,failed=stop.sum(),green_gas=(stop & g.heat.eq('GG')).sum(),
                 district=(stop & g.heat.eq('FW')).sum(),solvent=(g['budget'+str(i)]>=0).sum()))
        for key in ['score','budget','buys','grid_to_stop','heating','grid','operating','instant']:
            x=g.loc[done,key]
            percentiles.append(dict(policy=policy,metric=key,n=len(x),mean=x.mean(),**{f'q{q}':x.quantile(q/100) for q in (5,25,50,75,95)}))
        deals.append(g.set_index('seed'))
    s,c=deals[:2]
    transition=[]
    for level in ['complete','target']:
        for x in (0,1):
            for y in (0,1):
                mask=c[level].eq(x)&s[level].eq(y)
                transition.append(dict(endpoint=level,carbon=x,screened=y,n=mask.sum(),carbon_mean=c.score[mask].mean(),screened_mean=s.score[mask].mean()))
    save(pd.DataFrame(stats),'cards')
    save(pd.DataFrame(cats),'categories')
    save(pd.DataFrame(profiles),'failures')
    save(pd.DataFrame(transition),'transitions')
    save(pd.DataFrame(percentiles),'profiles')
    byseed=pd.DataFrame(dict(carbon=c.score,screened=s.score,delta=s.score-c.score)).reset_index()
    save(byseed,'pairs')
    print(pd.DataFrame(transition),pd.DataFrame(profiles)[:12],sep='\n')
if __name__=='__main__':generate()
