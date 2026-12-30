"""Simulate four planning rules and six original rules on identical cooperative deals."""
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from engine import (HERE, OLD, NEW, RULES, COMPONENTS, v1, climates, compile_engine,
                    python_model, reference)

OUT = HERE/'results'
STAGES = ['grid','common','climate','pv','check','capped']


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def summary(x):
    ok = x[:,1]==1
    score = x[ok,0]
    q10,median,q90 = np.quantile(score,[.1,.5,.9])
    result = dict(n=len(x),completed=ok.sum(),mean=score.mean(),sd=score.std(ddof=1),
                  p10=q10,median=median,p90=q90,negative=(score<0).sum(),
                  mean_buys=x[ok,2].mean(),mean_budget=x[ok,3].mean(),
                  pump_first_round=(x[ok,5]==1).sum(),pump_any=(x[ok,5]>0).sum(),
                  mean_imports=x[ok,8].mean(),above_35=(x[:,7]>35).sum(),
                  sha256=digest(x.astype('<i4').tobytes()))
    if x.shape[1]==13:
        assert ok.all() and (x[:,3]>=0).all() and (x[:,6]==4).all()
        assert np.array_equal(score,x[:,9:].sum(axis=1))
        result.update(zip(COMPONENTS,x[:,9:].mean(axis=0),strict=True))
    return result


def contrast(deltas):
    d = deltas.mean()
    half = 1.96*deltas.std(ddof=1)/np.sqrt(len(deltas))
    return dict(n_pair=len(deltas),delta=d,lo=d-half,hi=d+half,
                lower=(deltas<0).sum(),equal=(deltas==0).sum(),higher=(deltas>0).sum())


def paired(candidate, baseline):
    common = (candidate[:,1]==1)&(baseline[:,1]==1)
    x,y = candidate[common,0],baseline[common,0]
    return dict(candidate_points=x.mean(),baseline_points=y.mean(),**contrast(x-y))


def simulate():
    countries = climates()
    engine = compile_engine()
    streams = {key:v1.streams(seed) for key,seed in v1.SEEDS.items()}
    old = pd.read_csv(OLD/'results/runs.csv').set_index(['iso','pace','step','rule'])
    rows, comparisons, effects, paths = [], [], [], []
    scores, trace = {}, []
    for iso, row in countries[countries.included].iterrows():
        for pace in v1.SHARES:
            by_stage = {}
            for step in STAGES:
                sample = 'check' if step=='check' else 'original'
                b = v1.tables(row,pace,step if step in v1.STEPS else 'pv')
                if step=='capped':
                    b['grid_budget'] = b['grid_budget'][:36]+[b['grid_budget'][35]]*28
                k = dict(iso=iso,pace=pace,step=step)
                untreated = 4*b['heating_vp'][0][0]+sum(t[8] for t in b['grid_vp'])
                paths.append(dict(**k,untreated=untreated,k=b['k'],solar=b['solar'],
                                  **{f'r{i}':f for i,f in enumerate(b['factors'],1)}))
                x = by_stage[step] = engine(b,streams[sample])
                for rule,values in x.items():
                    result = summary(values)
                    if rule in v1.RULES:
                        assert result['sha256']==old.loc[(iso,pace,step,rule),'sha256']
                    rows.append(dict(**k,rule=rule,**result))
                    if rule!='horizon':
                        comparisons.append(dict(**k,rule=rule,**paired(values,x['horizon'])))
                if step in ('pv','check'):
                    scores[iso,pace,step] = np.stack([x[name][:,0] for name in NEW])
                # Validate one seed per stratum against the Python game, including components.
                j = (len(paths)*7919)%v1.N
                with python_model(b):
                    for name in NEW:
                        np.testing.assert_array_equal(x[name][j],reference(v1.SEEDS[sample]+j,name))
                    if (iso,pace,step)==('DE','slow','pv'):
                        for name in ['horizon','pair']:
                            np.testing.assert_array_equal(x[name][3],reference(v1.SEEDS[sample]+3,name,trace))
            for base,candidate in [('grid','common'),('common','climate'),('climate','pv'),('pv','capped')]:
                for rule in RULES:
                    effects.append(dict(iso=iso,pace=pace,rule=rule,contrast=candidate+'-'+base,
                                        **paired(by_stage[candidate][rule],by_stage[base][rule])))
        print(iso,flush=True)
    # Countries and paths reuse each seed. Average within seed before calculating uncertainty.
    pooled = []
    for group in ('included','strict'):
        members = countries.index[countries[group]]
        for step in ('pv','check'):
            for path in ('both','fast','slow'):
                paths_here = [p for p in v1.SHARES if path in (p,'both')]
                panel = np.stack([scores[i,p,step] for i in members for p in paths_here])
                for i,rule in enumerate(NEW):
                    candidate = panel[:,i].mean(axis=0)
                    baseline = panel[:,0].mean(axis=0)
                    # Compare integer sums for exact ties before dividing by the number of cases.
                    change = (panel[:,i]-panel[:,0]).mean(axis=0)
                    pooled.append(dict(group=group,step=step,pace=path,rule=rule,cases=len(panel),
                                       candidate_points=candidate.mean(),baseline_points=baseline.mean(),
                                       **contrast(change)))
    return dict(example=pd.DataFrame(trace).assign(iso='DE',pace='slow',step='pv'),
                countries=countries.reset_index(),paths=pd.DataFrame(paths),runs=pd.DataFrame(rows),
                paired=pd.DataFrame(comparisons),effects=pd.DataFrame(effects),pooled=pd.DataFrame(pooled))


def save(tables):
    inputs = [HERE/name for name in ['simulate.py','engine.py','strategies.cpp','extract_cdd.py','inputs/cdd.csv']]
    inputs += [OLD/name for name in ['replay.cpp','replay.py','validate.py','inputs/countries.csv',
                                      'inputs/map.json','results/runs.csv','results/orders.csv.gz']]
    inputs += [v1.MODEL/name for name in ['game.py','strategies.py','modes.py','board.json','cards.csv']]
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        tmp = Path(tmp)
        for name,frame in tables.items():
            frame.to_csv(tmp/(name+'.csv'),index=False,float_format='%.11g')
        manifest = dict(version='europe_v2',model='1.1.0',python='CPython 3.13.6',seeds=v1.SEEDS,
                        pass_probability=.05,n=v1.N,starts=int(tables['runs'].n.sum()),rules=RULES,
                        fields=v1.FIELDS,planning_extra_fields=COMPONENTS,cop=v1.COP,shares=v1.SHARES,
                        old_hashes_checked=len(tables['paths'])*len(v1.RULES),
                        python_games_checked=len(tables['paths'])*len(NEW)+2,
                        inputs={str(p.relative_to(HERE,walk_up=True)):digest(p.read_bytes()) for p in inputs},
                        results={p.name:digest(p.read_bytes()) for p in sorted(tmp.glob('*.csv'))})
        (tmp/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        OUT.mkdir(exist_ok=True)
        for f in tmp.iterdir():
            f.replace(OUT/f.name)


if __name__=='__main__':
    save(simulate())
