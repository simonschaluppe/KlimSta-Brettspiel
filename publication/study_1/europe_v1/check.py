"""Offline checks for the results, input integrity, contrasts and reference cases."""
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE/'results'


def check():
    manifest = json.loads((OUT/'manifest.json').read_text())
    for directory,key in [(HERE,'inputs'), (OUT,'results')]:
        for name,value in manifest[key].items():
            assert sha256((directory/name).read_bytes()).hexdigest()==value, name
    def read(name):
        return pd.read_csv(OUT/name)
    c, paths = read('countries.csv'), read('paths.csv')
    r, p, g = read('runs.csv'), read('paired.csv'), read('goals.csv')
    t, o = read('thresholds.csv'), read('orders.csv.gz')
    assert set(c.iso)==set('AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE'.split())
    assert len(c)==27 and len(paths)==len(t)==54
    assert (c.set_index('iso').loc['AT',['k','solar']]==1).all()
    np.testing.assert_allclose(c.hdd/3374.47,c.k)
    assert manifest['fixed_cop']==[2,2.5,3.333,4.54545,6.66]
    for v in paths.itertuples():
        factor = c.set_index('iso').loc[v.iso,'g_per_MJ']*3.6
        shares = [100,50,30,15] if v.pace=='fast' else [100,80,60,40]
        assert [round(factor*x/100) for x in shares]==[v.r1,v.r2,v.r3,v.r4]
    key = ['iso','pace','rule']
    assert len(r)==27*2*6*6 and not r.duplicated(key+['step']).any()
    assert r.n.eq(10000).all() and r.n.sum()==manifest['runs']==19440000
    assert ((r.hits<=r.completed)&(r.completed<=r.n)&(r.hits>=0)).all()
    np.testing.assert_allclose(r.hits/100,r.pct)
    assert r.peak_import.max()==45
    assert r.query("step in ('common','climate','pv') and iso=='AT'").groupby(key).sha256.nunique().eq(1).all()
    rates = r.set_index(key+['step']).pct
    assert len(p)==27*6*(2*4+4)
    for row in p.itertuples():
        iso,rule = row.iso,row.rule
        if row.pace=='both':
            step = row.contrast.split('_')[0]
            delta = rates[iso,'slow',rule,step]-rates[iso,'fast',rule,step]
        else:
            end,start = row.contrast.split('-')
            delta = rates[iso,row.pace,rule,end]-rates[iso,row.pace,rule,start]
        assert abs(delta-row.pp)<1e-8 and row.gained-row.lost==round(100*delta)
        assert row.lo<=row.pp+1e-8 and row.pp<=row.hi+1e-8
    assert len(g)==54*6*6*2 and not g.duplicated(key+['sample','target']).any()
    limits = t.merge(paths,on=['iso','pace']).merge(c,on='iso')
    for row in limits.itertuples():
        base = 4*round(row.k*200)+sum(round(v/5) for v in (row.r1,row.r2,row.r3,row.r4))
        assert base==row.untouched and 10*round(30*base/839)==row.relative
        assert 0<row.matched<=base and row.matched%10==0
    assert t.query('untouched<300').iso.tolist()==['MT']
    for sample,step in [('original','pv'),('check','check')]:
        a = g[g['sample']==sample]
        x = a.pivot(index=key,columns='target',values='pct')
        assert x[['fixed_72','fixed_196','printed','fixed_320']].diff(axis=1).iloc[:,1:].ge(0).all().all()
        np.testing.assert_allclose(x.printed,r[r.step==step].set_index(key).pct.sort_index())
    fit = g.query("target=='matched' and rule=='random' and sample=='original'").merge(t,on=key[:2])
    assert fit.training_hits.eq(fit.hits).all()
    assert len(o)==27*2*3*6*30
    feasible = o.pump_first.notna() & o.insulation_first.notna()
    assert o.saved.notna().equals(feasible)
    assert (o.loc[feasible,'saved']==(o.insulation_first-o.pump_first)[feasible]).all()
    assert (o.loc[feasible,'saved']==(o.avoided-o.extra)[feasible]).all()
    old = pd.read_csv(HERE.parent/'grid_v2/results/orders.csv').query("path!='board'")
    old['step'] = old.demand.replace({'printed':'grid'})
    keys = ['step','path','first','second','pump','insulation']
    both = old.merge(o.assign(path=o.iso+'_'+o.pace),on=keys,validate='one_to_one')
    assert len(both)==2160
    for field in ('pump_first','insulation_first','saved'):
        np.testing.assert_allclose(both[field+'_x'],both[field+'_y'],equal_nan=True)
    s = o.query("step=='climate' and first==2 and second==3")
    pivot = s.pivot(index=['iso','pump','insulation'],columns='pace',values='saved')
    assert (pivot.fast*pivot.slow<0).sum()==152
    pair = pivot.xs(('decentralized_air_source_heat_pump','insulation_passivehouse_fossil'),level=(1,2))
    assert pair.loc['DE'].tolist()==[4,-43] and (pair.fast*pair.slow<0).sum()==8
    print('EU-27 verified: 19,440,000 starts, 29,160 order comparisons, 2,160 prior controls.')


if __name__=='__main__':
    check()
