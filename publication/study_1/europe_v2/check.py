"""Offline checks for the English, score-based heating analysis."""
from pathlib import Path
from hashlib import sha256
import json
import pandas as pd
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE/'results'
PLANNERS = ['horizon','value','fabric','pair']


def check():
    m = json.loads((OUT/'manifest.json').read_text())
    for directory,key in [(HERE,'inputs'), (OUT,'results')]:
        for name,value in m[key].items():
            assert sha256((directory/name).read_bytes()).hexdigest()==value, name
    def read(name):
        return pd.read_csv(OUT/(name+'.csv'))
    c,r,p = read('countries'),read('runs'),read('paired')
    paths,e,u = read('paths'),read('effects'),read('pooled')
    assert set(c[~c.included].iso)=={'CY','MT'}
    assert set(c[c.included & ~c.strict].iso)=={'IT','ES','PT','GR'}
    assert c.included.equals(c.hdd>c.cdd) and c.strict.equals(c.ratio<.1)
    assert m['cop']==[2,2.5,3.333,4.54545,6.66]
    assert set(r.iso)==set(c[c.included].iso) and set(r.rule)==set(m['rules'])
    keys = ['iso','pace','step','rule']
    assert len(r)==25*2*6*10 and not r.duplicated(keys).any() and len(paths)==300
    assert (r.n==10000).all() and r.n.sum()==m['starts']==30_000_000
    assert (r.completed.between(1,r.n)).all() and (r.p10<=r['median']).all() and (r['median']<=r.p90).all()
    old = pd.read_csv(HERE.parent/'europe_v1/results/runs.csv')
    prior = r.merge(old,on=keys,validate='one_to_one')
    assert len(prior)==m['old_hashes_checked']==1800 and prior.sha256_x.eq(prior.sha256_y).all()
    planning = r[r.rule.isin(PLANNERS)]
    assert len(planning)==1200 and planning.completed.eq(planning.n).all()
    np.testing.assert_allclose(planning['mean'],planning[['heating','grid','operating','instant']].sum(axis=1),atol=1e-8)
    at = r.query("iso=='AT' and step in ('common','climate','pv')")
    assert at.groupby(['rule','pace']).sha256.nunique().eq(1).all()
    assert len(p)==2700 and len(e)==2000 and len(u)==48
    for df in (p,e,u):
        assert (df.lower+df.equal+df.higher==df.n_pair).all()
        assert (df.lo<=df.delta+1e-7).all() and (df.hi>=df.delta-1e-7).all()
        np.testing.assert_allclose(df.delta,df.candidate_points-df.baseline_points,atol=2e-7)
    match = p.merge(r,on=keys,validate='one_to_one')
    assert len(match)==len(p) and match.n_pair.eq(match.completed).all()
    np.testing.assert_allclose(match.candidate_points,match['mean'])
    rates = r.set_index(keys)['mean']
    for row in e[e.rule.isin(PLANNERS)].itertuples():
        a,b = row.contrast.split('-')
        prefix = row.iso,row.pace
        assert abs(row.delta-(rates[(*prefix,a,row.rule)]-rates[(*prefix,b,row.rule)]))<1e-7
    for row in u.itertuples():
        panel = r[(r.step==row.step)&(r.rule==row.rule)&r.iso.isin(c.loc[c[row.group],'iso'])]
        if row.pace!='both':
            panel = panel[panel.pace==row.pace]
        assert len(panel)==row.cases and abs(panel['mean'].mean()-row.candidate_points)<1e-7
    pairs = pd.read_csv(HERE.parent/'europe_v1/results/orders.csv.gz')
    pairs = pairs[pairs.iso.isin(r.iso)].query("step=='climate' and first==2 and second==3")
    assert len(pairs)==1500 and pairs.saved.notna().all()
    assert pairs.saved.eq(pairs.insulation_first-pairs.pump_first).all()
    print('Verified 25 countries, 10 rules, both grid paths and all score comparisons.')


if __name__=='__main__':
    check()
