"""Offline checks for the matched timing and offer experiments."""
import json
from hashlib import sha256
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE/'results'


def check():
    m = json.loads((OUT/'manifest.json').read_text())
    for directory,key in [(HERE,'input_hashes'),(OUT,'results')]:
        for name,value in m[key].items():
            assert sha256((directory/name).read_bytes()).hexdigest()==value,name
    def read(name):
        return pd.read_csv(OUT/(name+'.csv'))
    r,p,u,a,t = map(read,('scores','pathways','pooled','offers','interventions'))
    key = ['sample','iso','pace']
    assert len(r)==800 and not r.duplicated(key+['rule']).any()
    assert set(r.rule)==set(m['rules']) and r.n.eq(10000).all() and r.n.sum()==m['starts']
    assert set(r['sample'])==set(m['seeds']) and np.ptp(list(m['seeds'].values()))>=10000
    np.testing.assert_allclose(r['mean'],r[['heating','grid','operating','instant']].sum(axis=1),atol=1e-8)
    means = r.pivot(index=key,columns='rule',values='mean')
    for rule in m['rules']:
        ref = 'pair' if rule=='pair_gate' else 'horizon'
        x = r[r.rule==rule].set_index(key).sort_index()
        np.testing.assert_allclose(x.delta,means[rule]-means[ref],atol=1e-8)
    for df in (r,u,t):
        assert (df.lo<=df.delta+1e-8).all() and (df.hi>=df.delta-1e-8).all()
        if 'lower' in df:
            assert (df.lower+df.tied+df.higher==10000).all()
    screen = pd.read_csv(HERE.parent/'europe_v2/results/countries.csv')
    assert set(screen.loc[screen.included,'iso'])==set(r.iso)
    assert len(u)==2*2*3*8
    for row in u.itertuples():
        panel = r[(r['sample']==row.sample)&(r.rule==row.rule)]
        if row.group=='strict':
            panel = panel[panel.iso.isin(screen.loc[screen.strict,'iso'])]
        if row.pace!='both':
            panel = panel[panel.pace==row.pace]
        assert len(panel)==row.cases and abs(panel['mean'].mean()-row.mean)<1e-7
        assert abs(panel.delta.mean()-row.delta)<1e-7
    baseline = pd.read_csv(HERE.parent/'europe_v2/results/runs.csv').query("step=='pv'")
    prior = r[r['sample']=='original'].merge(baseline,on=['iso','pace','rule'],validate='one_to_one')
    assert len(prior)==150
    for col in ['mean','heating','grid','operating','instant']:
        np.testing.assert_allclose(prior[col+'_x'],prior[col+'_y'])
    assert len(p)==1600
    for _,rows in p.groupby('axis'):
        g = rows.groupby(key).sum(numeric_only=True)
        assert g.n.eq(10000).all()
        np.testing.assert_allclose(g.total_delta/10000,means.fabric-means.horizon,atol=1e-8)
    assert len(a)==400 and a.n.sum()*2==m['controlled_replays']
    assert (a.n<=a.exposed).all() and a.n.gt(0).all()
    assert a.groupby(key).r1_gap.nunique().eq(1).all()
    assert a.groupby(key).n.nunique().eq(1).all()
    assert (a.gate_pump<=a.n).all() and (a.gate_insulation<=a.n).all()
    assert (a.to_insulate<=a.favour_gate).all() and (a.to_horizon+a.favour_gate+a.tie<=a.n).all()
    assert a.query("cell=='neither'")[['to_insulate','to_horizon']].eq(0).all().all()
    case = read('example')
    assert len(case)==16 and case.seed.eq(2100022).all() and case.budget.ge(0).all()
    assert case.query('round==4').points.tolist()==[390,400,390,356]
    assert case.query('round==1').groupby('rule').played.nunique().eq(1).all()
    for sample,arms in a.groupby('sample'):
        g = arms.groupby('cell').sum(numeric_only=True)
        gap = (g.fabric-g.horizon)/g.n
        z = t[t['sample']==sample].set_index('contrast')
        assert z.eligible.eq(g.n.iloc[0]).all()
        np.testing.assert_allclose(z.loc[gap.index,'delta'],gap)
        assert abs(z.loc['both_vs_neither','delta']-gap.both+gap.neither)<1e-7
        assert abs(z.loc['ins_average','delta']+z.loc['pump_average','delta']
                   -z.loc['both_vs_neither','delta'])<1e-7
    print(f"Verified {m['starts']:,} policy starts and {m['controlled_replays']:,} controlled replays.")


if __name__=='__main__':
    check()
