"""Recompute the four experiments and validate before replacing the result files."""
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd
from replay import (HERE, MODEL, RULES, FIELDS, N, SEEDS, STEPS, SHARES, COP, tables, countries,
                    compile_replay, streams)
from validate import baseline, prior_paths, check_sample, orders

OUT = HERE / 'results'
ABSOLUTE = {'fixed_72':72, 'fixed_196':196, 'printed':300, 'fixed_320':320}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fit(b, random):
    untouched = 4*b['heating_vp'][0][0]+sum(t[8] for t in b['grid_vp'])
    options = np.arange(10, untouched+1, 10)
    hits = np.searchsorted(np.sort(random[random[:,1]==1,0]), options)
    i = min(range(len(hits)), key=lambda i:(abs(hits[i]-3242),abs(options[i]-300),options[i]))
    return dict(untouched=untouched, relative=10*round(30*untouched/839),
                matched=int(options[i]), training_hits=int(hits[i]))


def success(run, target=300):
    return (run[...,1]==1) & (run[...,0]<target)


def difference(before, after):
    delta = 100*(after.astype(float)-before.astype(float))
    half = 1.96*delta.std(ddof=1)/np.sqrt(len(delta))
    return dict(gained=(delta>0).sum(), lost=(delta<0).sum(), pp=delta.mean(),
                lo=delta.mean()-half, hi=delta.mean()+half)


def summary(x):
    ok = x[:,1]==1
    scores = x[ok,0]
    return dict(n=len(x), completed=ok.sum(), hits=success(x).sum(), pct=100*success(x).mean(),
                mean_points=scores.mean(), median_points=np.median(scores),
                mean_imports=x[ok,8].mean(), mean_buys=x[:,2].mean(),
                pump_r1=(x[:,5]==1).sum(), pump_any=(x[:,5]>0).sum(),
                peak_import=x[:,7].max(), above_35=(x[:,7]>35).sum(),
                sha256=digest(x.astype('<i4').tobytes()))


def simulate():
    engine = compile_replay()
    draws = {sample:streams(start) for sample,start in SEEDS.items()}
    reference = baseline(engine, draws['original'])
    data = countries()
    runs, pairs, targets, thresholds, paths, timing = [], [], [], [], [], []
    for iso, row in data.iterrows():
        previous = {}
        for pace in SHARES:
            key = dict(iso=iso, pace=pace)
            results = {}
            for step in STEPS:
                b = tables(row,pace,step)
                x = engine(b,draws['original'])
                if step=='grid' and iso in ('AT','DE','PL'):
                    prior_paths(reference, iso, pace, x)
                if step=='grid':
                    paths.append(dict(**key, **{f'r{i}':f for i,f in enumerate(b['factors'],1)}))
                if step in ('grid','common','climate'):
                    timing.extend(orders(b, step, iso, pace))
                if iso=='AT' and step in ('climate','pv'):
                    np.testing.assert_array_equal(x,results['common'])
                results[step] = x
            fit_result = fit(b,results['pv'][0])
            thresholds.append(dict(**key, **fit_result))
            results['check'] = engine(b,draws['check'])
            # Additional robustness check: charge the last printed price above 35.
            capped = dict(b,grid_budget=b['grid_budget'][:36]+[b['grid_budget'][35]]*28)
            results['capped'] = engine(capped,draws['original'])
            if 13+np.max(b['hp_grid'])<=35:
                np.testing.assert_array_equal(results['pv'],results['capped'])
            for step,x in results.items():
                sample = 'check' if step=='check' else 'original'
                b = capped if step=='capped' else tables(row,pace,'pv' if step=='check' else step)
                check_sample(b, SEEDS[sample], x)
                for rule, values in zip(RULES,x):
                    info = dict(**key, step=step, rule=rule)
                    runs.append(dict(**info, **summary(values)))
                    if step in ('pv','check'):
                        limits = dict(ABSOLUTE, relative=fit_result['relative'], matched=fit_result['matched'])
                        for kind, limit in limits.items():
                            hit = success(values,limit)
                            targets.append(dict(**key, sample=sample, rule=rule, target=kind,
                                                limit=limit, hits=hit.sum(), pct=100*hit.mean(),
                                                **difference(success(values),hit)))
            for first, last in zip(STEPS,STEPS[1:]+['capped']):
                for rule,a,z in zip(RULES,results[first],results[last]):
                    pairs.append(dict(**key, contrast=last+'-'+first, rule=rule,
                                      **difference(success(a),success(z))))
            if pace=='slow':
                for step in STEPS:
                    for rule,a,z in zip(RULES,previous[step],results[step]):
                        pairs.append(dict(iso=iso,pace='both',contrast=step+'_slow-fast',rule=rule,
                                          **difference(success(a),success(z))))
            previous = results
        print(iso, 'checked', flush=True)
    return dict(countries=data.reset_index(), paths=pd.DataFrame(paths), runs=pd.DataFrame(runs),
                paired=pd.DataFrame(pairs), goals=pd.DataFrame(targets),
                thresholds=pd.DataFrame(thresholds), orders=pd.DataFrame(timing))


def archive(frames):
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        folder = Path(folder)
        for name, df in frames.items():
            if name=='orders':
                df.to_csv(folder/'orders.csv.gz',index=False,float_format='%.10g',
                          compression={'method':'gzip','mtime':0})
            else:
                df.to_csv(folder/(name+'.csv'),index=False,float_format='%.10g')
        files = list(HERE.glob('*.py')) + [HERE/'replay.cpp'] + sorted((HERE/'inputs').glob('*'))
        files += [MODEL/k for k in ('game.py','strategies.py','modes.py','board.json','cards.csv')]
        inputs = {str(f.relative_to(HERE,walk_up=True)):digest(f.read_bytes()) for f in sorted(files)
                  if f.name not in ('figures.py','check.py')}
        manifest = dict(version='europe_v1', model='1.1.0', python='CPython 3.13.6', n=N, seeds=SEEDS,
                        pass_probability=.05, rules=RULES, paths=SHARES, fixed_cop=COP, fields=FIELDS,
                        runs=int(frames['runs'].n.sum()), verification=dict(printed=60000, prior=240000,
                        python_sample=len(frames['runs'])*3), inputs=inputs,
                        results={f.name:digest(f.read_bytes()) for f in sorted(folder.glob('*.csv*'))})
        (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        OUT.mkdir(exist_ok=True)
        for f in sorted(folder.iterdir()):
            f.replace(OUT/f.name)


if __name__=='__main__':
    archive(simulate())
