"""Summarise the exploratory contexts with one paired observation per seed."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results'

def load(out=OUT):
    manifest = json.loads((out/'manifest.json').read_text())
    for name,value in manifest['inputs'].items():
        assert hashlib.sha256((ROOT.parent/name).read_bytes()).hexdigest()==value
    path = out/'panel.csv.gz'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==manifest['panel_sha256']
    a = pd.read_csv(path)
    assert len(a)==300000 and not a.duplicated(['context','seed','policy']).any()
    assert a.groupby(['context','policy']).size().eq(10000).all()
    assert a.seed.between(2100000,2109999).all()
    assert (a.complete.eq(1)==(a.rounds.eq(4)&a.budget.ge(0))).all()
    a['score']=a.score_to_stop.where(a.complete==1)
    a['target']=a.score.lt(300)
    # Policies which ignore emission factors should play identically on the clean grid.
    blind=a[~a.policy.isin(['budget_check','decarbonizer'])]
    cols=['budget','heat','buys','rounds','complete','bought_gg','heating','instant','operating']
    def subset(c):
        return blind[blind.context==c].set_index(['seed','policy'])[cols].sort_index()
    assert subset('reference').equals(subset('clean_grid'))
    return a

def comparison(x,y):
    d=100*(x.astype(float)-y.astype(float))
    se=d.sem()
    return dict(n=len(d),gains=(d>0).sum(),losses=(d<0).sum(),difference_pp=d.mean(),
                lo=d.mean()-1.96*se,hi=d.mean()+1.96*se)

def summarize(a,out=OUT):
    summary=a.groupby(['context','policy'],sort=False).agg(
        starts=('seed','size'), finishes=('complete','sum'),target=('target','sum'),
        median=('score','median'),bought_gg=('bought_gg','sum')).reset_index()
    summary['rank']=summary.groupby('context').target.rank(method='min',ascending=False).astype(int)
    comparison_rows=[]
    for metric in ['target','complete']:
        m=a.pivot(index='seed',columns=['context','policy'],values=metric)
        assert not m.isna().any().any()
        for ctx in a.context.unique():
            comparison_rows.append(dict(context=ctx,metric=metric,policy='budget_check',base='decarbonizer',
                **comparison(m[ctx,'budget_check'],m[ctx,'decarbonizer'])))
            if ctx!='reference':
                for p in a.policy.unique():
                    comparison_rows.append(dict(context=ctx,metric=metric,policy=p,base='reference',
                        **comparison(m[ctx,p],m['reference',p])))
    def outcome(policy):
        g=a[(a.policy==policy)&a.context.eq('reference')].set_index('seed')
        return g.heat.mask(g.complete==1,'finished_300_or_more').mask(g.target,'below_300')
    flow=pd.crosstab(outcome('decarbonizer').rename('carbon'),outcome('budget_check').rename('screened'))
    assert flow.values.sum()==10000
    flow.to_csv(out/'outcomes.csv')
    paired=pd.DataFrame(comparison_rows)
    paired.to_csv(out/'paired.csv',index=False,float_format='%.6f')
    summary.to_csv(out/'summary.csv',index=False)
    print(summary.pivot(index='policy',columns='context',values='target').to_string())
    print(summary.pivot(index='policy',columns='context',values='finishes').to_string())
    print(paired.query("base=='decarbonizer' and metric=='target'").to_string(index=False))
    print(flow)
if __name__=='__main__':
    summarize(load())
