"""Generate study tables, never impute terminal scores for failures."""
import sys, hashlib, gzip, json
from pathlib import Path
import numpy as np
import pandas as pd
from run import HERE, design, policies, MODEL, sha

d=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'
meta=json.loads((d/'manifest.json').read_text())
for f,h in meta['inputs'].items():
    assert sha((HERE if f in ['protocol.md','run.py'] else MODEL)/f)==h
with gzip.open(d/'starts.csv.gz') as stream:
    assert hashlib.sha256(stream.read()).hexdigest()==meta['uncompressed_sha256']
a=pd.read_csv(d/'starts.csv.gz')
assert len(a)==246000 and not a.duplicated(['mode','p','seed','policy']).any()
assert (a.complete==((a.rounds==4)&(a.budget>=0))).all()
assert (a.score_to_stop==a.heating+a.grid+a.operating+a.instant).all()
a['score']=a.score_to_stop.where(a.complete==1)
a['target']=(a.score<300).astype(int)
summary=[]; pairs=[]; credits=[]
for mode,start,n,p in design:
    sub=a[(a['mode']==mode)&(a.p==p)]
    groups={k:g.set_index('seed').sort_index() for k,g in sub.groupby('policy')}
    for k in policies:
        g=groups[k]
        assert list(g.index)==list(range(start,start+n))
        v=g.score.dropna()
        neg=g[g.score<0]
        row=dict(mode=mode,p=p,policy=k)
        summary.append(dict(**row,n=n,completed=len(v),target=g.target.sum(),negative=len(neg),
             mean=v.mean(),q25=v.quantile(.25),median=v.median(),q75=v.quantile(.75),
             purchases=g.buys.mean(),failed_GG=((g.complete==0)&(g.heat=='GG')).sum(),
             failed_FW=((g.complete==0)&(g.heat=='FW')).sum()))
        if len(neg):
            credits.append(dict(**row,n=len(neg),operating_only=((neg.operating<0)&(neg.instant>=0)).sum(),
                         instant_only=((neg.instant<0)&(neg.operating==0)).sum(),
                         both=((neg.instant<0)&(neg.operating<0)).sum(),
                         **{c:neg[c].mean() for c in ['heating','grid','operating','instant','score']}))
        if mode not in ('cap','cooperative') or k=='random':continue
        for base in (['random','decarbonizer'] if k=='budget_check' else ['random']):
            b=groups[base]
            for metric in ('complete','target','score'):
                x=(g[metric]-b[metric]).dropna()
                if metric!='score':x=x*100
                se=x.sem()
                pairs.append(dict(**row,base=base,metric=metric,n=len(x),higher=(x>0).sum(),lower=(x<0).sum(),
                    difference=x.mean(),se=se,lo=x.mean()-1.96*se,hi=x.mean()+1.96*se))
for file,rows in [('summary',summary),('paired',pairs),('negative',credits)]:
    pd.DataFrame(rows).to_csv(d/(file+'.csv'),index=False,float_format='%.6f')
