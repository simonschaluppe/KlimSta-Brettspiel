"""Audit the archived analysis or compare it with a fresh replay (optional directory)."""
from pathlib import Path
import gzip
import hashlib
import json
import sys
import pandas as pd
import numpy as np

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
HP = STUDY/'heat_pump_v1'/'results'


def content(f):
    return gzip.decompress(f.read_bytes()) if f.suffix=='.gz' else f.read_text(encoding='utf8').encode()


def check(folder):
    meta = json.loads((folder/'manifest.json').read_text())
    for directory,key in [(STUDY,'inputs'),(folder,'outputs')]:
        for name,expected in meta[key].items():
            assert hashlib.sha256(content(directory/name)).hexdigest()==expected, name
    paths = list(meta['factors_g_kWh'])
    table = pd.read_csv(folder/'lookup.csv')
    for path,rows in table.groupby('path'):
        assert rows.intensity.tolist()==meta['factors_g_kWh'][path]
        if path!='board':
            factor = rows.intensity.to_numpy()[:,None]
            assert np.array_equal(rows.iloc[:,3:],np.rint(np.arange(36)*25*factor/1000))
    data = pd.read_csv(folder/'orders.csv')
    assert len(data)==1800 and len(data.dropna(subset=['saved']))==1650
    pair = "pump=='decentralized_air_source_heat_pump' and insulation=='insulation_passivehouse_fossil'"
    adj = data[data.second==data['first']+1].dropna(subset=['saved'])
    for demand,wins in [('printed',[85,85,85,42,6]),('common',[85,85,85,36,0])]:
        archived = pd.read_csv(HP/f'orders_{demand}.csv').query('initial==0').rename(columns={'first_round':'first'})
        q = adj.loc[adj.demand==demand]
        assert q.groupby('path').size().loc[paths].tolist()==[85]*5
        assert (q.saved>0).groupby(q.path).sum().loc[paths].tolist()==wins and q.saved.ne(0).all()
        cols = ['first','pump','insulation','pump_first','insulation_first','saved']
        assert len(q[q.path=='board'].merge(archived,on=cols,validate='one_to_one'))==85
    printed = adj.query(pair+" and demand=='printed'")
    assert printed.pivot(index='path',columns='first',values='saved').loc[paths].values.tolist()==[
        [55,78,86],[29,65,78],[29,43,57],[-183,-42,15],[-183,-126,-70]]
    # The effect of R1 → R4 must equal the sum of the three adjacent effects.
    complete = data.query(pair+" and demand=='printed' and first==1 and second==4").set_index('path')
    assert complete.saved.sort_index().equals(printed.groupby('path').saved.sum())
    scores = pd.read_csv(folder/'scores.csv.gz')
    assert len(scores)==30000
    for path in paths:
        t = table.loc[table.path==path].iloc[:,3:].to_numpy()
        grid = scores[[f'grid_{r}' for r in range(1,5)]].to_numpy()
        assert np.array_equal(scores.other+t[np.arange(4),grid].sum(axis=1),scores[path])
    deals = pd.read_csv(HP/'deals.csv.gz').query('surcharge==0').set_index(['seed','rule']).fillna('')
    assert scores.set_index(['seed','rule']).board.sort_index().equals(deals.points.sort_index())
    a,b = (deals.xs(k,level='rule').sort_index() for k in ('early','insulate'))
    match = (a.pump==b.pump)&(a.insulation==b.insulation)
    assert match.sum()==3682 and a[match].equals(b[match])
    assert ((a.points<300)&(b.points>=300)).sum()==1991 and ((b.points<300)&(a.points>=300)).sum()==2
    wide = scores.pivot(index='seed',columns='rule',values=paths)
    for row in pd.read_csv(folder/'summary.csv').itertuples():
        x = wide[row.path][row.rule]
        diff = wide[row.path].insulate-x
        assert (x<300).sum()==row.below300 and np.isclose(diff.mean(),row.mean_saved)
        assert np.isclose(row.lo,diff.mean()-1.96*diff.sem(),atol=1e-5)
    full = pd.read_csv(folder/'full.csv.gz')
    assert len(full)==100000 and not full.duplicated(['path','rule','seed']).any()
    assert full.completed.eq(full.adjusted.notna()).all()
    full['hit'] = full.completed.eq(1)&full.points_to_stop.lt(300)
    for r in pd.read_csv(folder/'full_summary.csv').itertuples():
        x = full[full.path==r.path]
        u = x[x.rule==r.rule]
        assert (len(u),u.completed.sum(),u.hit.sum(),u.adjusted.lt(300).sum(),u.pump_round.eq(1).sum())==(
            10000,r.finished,r.target,r.adjusted_target,r.pump_r1)
        if r.rule=='budget_check':
            y = x.pivot(index='seed',columns='rule',values='hit').astype(int)
            diff = (y.budget_check-y.decarbonizer)*100
            assert np.allclose([r.difference_pp,r.lo,r.hi],
                [diff.mean(),diff.mean()-1.96*diff.sem(),diff.mean()+1.96*diff.sem()],atol=1e-5)
    print('Grid checks passed. 1,650 matched reversals, 30,000 fixed paths and 100,000 full-deck starts including replay.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without optimisation.')
    folder = HERE/'results'
    check(folder)
    if len(sys.argv)>1:
        for f in folder.iterdir():
            assert content(f)==content(Path(sys.argv[1])/f.name),f
        print('Replay matches all archived files after decompression.')
