"""Fit optional challenges on prior Random starts and evaluate them on separate deals."""
from pathlib import Path
import hashlib
import json
import sys
import pandas as pd
import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE/'results'
RULES = ['random','insulator','decarbonizer','budget_check']


def paired(a,b):
    # Both series are indexed by seed. The paired mean uses all starts.
    assert a.index.equals(b.index) and a.index.is_unique and len(a)==10000
    delta = (a.astype(int)-b.astype(int))*100
    d = delta.mean()
    h = 1.96*delta.sem()
    return dict(gained=(delta>0).sum(),lost=(delta<0).sum(),difference_pp=d,lo=d-h,hi=d+h)


def fit(calibration, lookup):
    assert set(calibration.seed)==set(range(2100000,2110000))
    assert calibration.rule.eq('random').all() and len(calibration)==10000
    solvent = calibration[calibration.completed==1]
    ref = (solvent.board<300).sum()
    assert ref==3242
    rows = []
    for path,t in lookup.groupby('path',sort=False):
        base = 800+int(t.g8.sum())
        choices = np.arange(10,base+1,10)
        counts = np.searchsorted(np.sort(solvent[path].values),choices,side='left')
        i = min(range(len(choices)),key=lambda i:(abs(counts[i]-ref),abs(choices[i]-300),choices[i]))
        rows.append(dict(path=path,untouched=base,printed=300,relative=10*round(30*base/839),
                         matched=choices[i],training_hits=counts[i]))
    return pd.DataFrame(rows)


def analyze(folder):
    fixed = pd.read_csv(folder/'fixed.csv.gz')
    adaptive = pd.read_csv(folder/'full.csv.gz')
    lookup = pd.read_csv(folder/'lookup.csv')
    targets = fit(fixed.query("rule=='random' and seed<2110000"),lookup)
    out,rest = [],[]
    for name,start in [('original',2100000),('new',5100000)]:
        f = fixed[fixed.seed.between(start,start+9999)]
        a = adaptive[adaptive.seed.between(start,start+9999)]
        index = pd.Index(range(start,start+10000),name='seed')
        refs = {}
        for target in targets.itertuples():
            path = target.path
            hits = {}
            for rule in RULES:
                if rule in RULES[:2]:
                    g = f[f.rule==rule].set_index('seed').sort_index()
                    points = g[path]
                else:
                    g = a[(a.rule==rule)&(a.path==path)].set_index('seed').sort_index()
                    points = g.points_to_stop
                assert g.index.equals(index)
                valid = g.completed.eq(1)
                for criterion in ['printed','relative','matched']:
                    threshold = getattr(target,criterion)
                    now = valid & points.lt(threshold)
                    if path=='board':
                        refs[rule] = now
                    hits[rule,criterion] = now
                    out.append(dict(sample=name,path=path,rule=rule,criterion=criterion,
                                    threshold=threshold,starts=len(now),finished=valid.sum(),hit=now.sum(),
                                    **paired(now,refs[rule])))
                if rule in RULES[2:]:
                    rest.append(dict(sample=name,path=path,rule=rule,n=len(g),finished=valid.sum(),
                                     target=hits[rule,'printed'].sum(),adjusted_target=(valid & g.adjusted.lt(300)).sum(),
                                     pump_r1=g.pump_round.eq(1).sum(),
                                     **(paired(hits[rule,'printed'],hits['decarbonizer','printed'])
                                        if rule=='budget_check' else {})))
    return {'targets.csv':targets,'performance.csv':pd.DataFrame(out),'full_summary.csv':pd.DataFrame(rest)}


def run(folder):
    tables = analyze(folder)
    meta = json.loads((folder/'manifest.json').read_text())
    meta['inputs']['grid_v2/analyze.py'] = hashlib.sha256(Path(__file__).read_text().encode()).hexdigest()
    for name,table in tables.items():
        table.to_csv(folder/name,index=False,float_format='%.5f',lineterminator='\n')
        meta['outputs'][name]=hashlib.sha256((folder/name).read_bytes()).hexdigest()
    (folder/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(tables['targets.csv'].to_string(index=False))
    t=tables['performance.csv'].query("sample=='new'")
    print(t.pivot(index='path',columns=['rule','criterion'],values='hit').to_string())


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else RESULTS)
