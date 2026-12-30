"""Cross-check archived outputs, calibration and reference seeds. Optional replay directory."""
from pathlib import Path
import sys
import json
import gzip
import hashlib
import pandas as pd
import numpy as np

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESULTS = HERE/'results'
V1 = STUDY/'grid_v1/results'


def data(file):
    return gzip.decompress(file.read_bytes()) if file.suffix=='.gz' else file.read_text().encode()


def check(folder=RESULTS):
    meta = json.loads((folder/'manifest.json').read_text())
    for directory,key in [(STUDY,'inputs'),(folder,'outputs')]:
        for filename,digest in meta[key].items():
            f = directory/filename
            assert hashlib.sha256(data(f)).hexdigest()==digest,f
    paths = list(meta['factors_g_kWh'])
    for filename in ['lookup.csv','orders.csv','summary.csv','scores.csv.gz','full.csv.gz']:
        orig = pd.read_csv(V1/filename)
        new = pd.read_csv(folder/filename)
        if 'path' in orig:
            new = new[new.path.isin(orig.path.unique())]
        if 'seed' in orig:
            new = new[new.seed<2110000]
        pd.testing.assert_frame_equal(orig,new[orig.columns].reset_index(drop=True),check_exact=True)
    lookup = pd.read_csv(folder/'lookup.csv')
    for path,g in lookup.groupby('path'):
        assert list(g.intensity)==meta['factors_g_kWh'][path]
        if path!='board':
            start = meta['anchors_g_MJ'][path[:2]]
            factors = np.rint(start*3.6*np.array(meta['fractions_percent'][path[3:]])/100)
            assert np.array_equal(g.intensity,factors)
            assert np.array_equal(g.iloc[:,3:],np.rint(factors[:,None]*np.arange(36)/40))
    orders = pd.read_csv(folder/'orders.csv')
    assert len(orders)==2520 and orders.saved.count()==2310
    assert (orders.saved.dropna()==(orders.insulation_first-orders.pump_first).dropna()).all()
    adj = orders.query('second==first+1').dropna(subset=['saved'])
    for name,wins in [('printed',[85,85,85,66,48,42,6]),('common',[85,85,85,60,38,36,0])]:
        a=adj[adj.demand==name]
        assert a.groupby('path').size().eq(85).all() and not a.saved.eq(0).any()
        assert a.saved.gt(0).groupby(a.path).sum()[paths].tolist()==wins
    air = adj.query("pump=='decentralized_air_source_heat_pump' and insulation=='insulation_passivehouse_fossil' and demand=='printed'")
    for path,t in lookup.groupby('path'):
        assert np.array_equal(air[air.path==path].saved,(100+t.g8-t.g26).iloc[:3])
    restricted = pd.read_csv(folder/'scores.csv.gz')
    fixed = pd.read_csv(folder/'fixed.csv.gz')
    adaptive = pd.read_csv(folder/'full.csv.gz')
    assert len(adaptive)==280000 and len(fixed)==40000 and len(restricted)==30000
    assert not adaptive.duplicated(['path','rule','seed']).any()
    assert not fixed.duplicated(['seed','rule']).any()
    base = pd.read_csv(STUDY/'results/starts.csv.gz')
    base = base[(base['mode']=='cooperative') & base.p.eq(.05)].set_index(['seed','policy'])
    for frames,columns in [(fixed,['g1','g2','g3','g4']),(restricted,[f'grid_{i}' for i in range(1,5)])]:
        for path,t in lookup.groupby('path'):
            amounts = t.iloc[:,3:].to_numpy()[np.arange(4),frames[columns].to_numpy()]
            assert np.array_equal(frames.other+amounts.sum(axis=1),frames[path])
    for frame,col in [(fixed,'board'),(adaptive.query("path=='board'"),'points_to_stop')]:
        rows = frame[frame.seed<2110000].set_index(['seed','rule'])
        reference = base.loc[rows.index]
        assert np.array_equal(reference[['complete','budget','score_to_stop']],rows[['completed','budget',col]])
    calibration = fixed.query("rule=='random' and seed<2110000 and completed==1")
    targets = pd.read_csv(folder/'targets.csv').set_index('path')
    assert targets.loc[paths,'matched'].tolist()==[300,330,360,440,530,590,710]
    for k,t in targets.iterrows():
        assert t.untouched==800+lookup[lookup.path==k].g8.sum()
        assert t.relative==round(t.untouched*300/839,-1)
        assert t.matched==min(range(10,t.untouched+1,10),
              key=lambda v:(abs((calibration[k]<v).sum()-3242),abs(v-300),v))
    results = pd.read_csv(folder/'performance.csv')
    assert len(results)==168
    for sample,start in [('original',2100000),('new',5100000)]:
        for rule in ['random','insulator','decarbonizer','budget_check']:
            if rule in ('random','insulator'):
                df = fixed[fixed.rule==rule].set_index('seed').loc[start:start+9999]
                scores = df[paths].astype(float).where(df.completed==1,np.inf,axis=0)
            else:
                df = adaptive[(adaptive.rule==rule)&(adaptive.seed.between(start,start+9999))].copy()
                df['points_to_stop']=df.points_to_stop.astype(float).where(df.completed==1,np.inf)
                scores = df.pivot(index='seed',columns='path',values='points_to_stop')
            assert sorted(scores.index)==list(range(start,start+10000))
            ref = scores.board<300
            for r in results[(results['sample']==sample)&(results.rule==rule)].itertuples():
                assert r.threshold==targets.loc[r.path,r.criterion]
                hit=scores[r.path]<r.threshold
                d=hit.astype(int)-ref.astype(int)
                assert (hit.sum(),(hit & ~ref).sum(),(~hit & ref).sum())==(r.hit,r.gained,r.lost)
                assert r.finished==np.isfinite(scores[r.path]).sum()
                assert np.allclose([r.difference_pp,r.lo,r.hi],100*np.array(
                    [d.mean(),d.mean()-1.96*d.sem(),d.mean()+1.96*d.sem()]),atol=1e-5)
    print('Verified prior grids, 2,310 matched reversals and all 168 comparisons across two seed sets.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without optimisation.')
    check()
    if len(sys.argv)>1:
        for f in RESULTS.iterdir():
            assert data(f)==data(Path(sys.argv[1])/f.name),f
        print('Replay matches every archived result after decompression.')
