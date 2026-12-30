"""Replay the frozen electricity experiment with Germany and a separate set of deals."""
from pathlib import Path
import csv
import gzip
import json
from multiprocessing import Pool
import platform
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
V1 = STUDY/'grid_v1'
sys.path.insert(0,str(V1))
import run_grid as old
import full_deck

ANCHORS = {'AT':43.8,'DE':103.8,'PL':174.8}
PATHS = {'board':old.PATHS['board']}
for country,start in ANCHORS.items():
    for pace,shares in old.SHARES.items():
        PATHS[country+'_'+pace] = [round(start*3.6*s/100) for s in shares]
# Process-local tables. The frozen functions read these dictionaries on each call.
old.PATHS = PATHS
old.TABLES.clear()
old.TABLES.update({k:old.lookup(v) for k,v in PATHS.items()})
old.TABLES['board'] = old.BOARD['grid_vp']
TABLES = old.TABLES
SETS = {'original':2100000,'new':5100000}


def read(path):
    opener = gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt',encoding='utf8') as f:
        yield from csv.DictReader(f)


def fixed_batch(start):
    old.game.BOARD = old.BOARD
    rows = []
    for seed in range(start,start+100):
        for policy in ('random','insulator'):
            g = old.game.simulate(seed,policy,.05)
            imports = [r['grid_import'] for r in g.rounds]
            grid = sum(r['emissions']['grid'] for r in g.rounds)
            # Zero imports pad intervals after insolvency. No failed game qualifies.
            imports.extend([0]*(4-len(imports)))
            points = {k:old.score(imports,g.vp-grid,table) for k,table in TABLES.items()}
            assert points['board']==g.vp
            rows.append(dict(seed=seed,rule=policy,completed=int(g.completed),budget=g.budget,
                             other=g.vp-grid,**{f'g{i+1}':x for i,x in enumerate(imports)},**points))
    return rows


def run(dest):
    if platform.python_version()!='3.13.6' or not __debug__:
        raise SystemExit('Use CPython 3.13.6 without optimisation.')
    source = V1/'results'
    meta = json.loads((source/'manifest.json').read_text())
    for root,key in [(STUDY,'inputs'),(source,'outputs')]:
        for name,expected in meta[key].items():
            assert old.sha(root/name)==expected, name
    for root,filename in [(STUDY/'results','starts.csv.gz'),(old.HP,'deals.csv.gz')]:
        baseline = json.loads((root/'manifest.json').read_text())
        for name,value in baseline['inputs'].items():
            p = old.MODEL/name if root!=old.HP and (old.MODEL/name).is_file() else STUDY/name
            assert old.sha(p)==value, p
        digest = baseline['uncompressed_sha256']
        assert old.sha(root/filename)==(digest[filename] if isinstance(digest,dict) else digest)
    dest.mkdir(exist_ok=False)
    old.write(dest/'lookup.csv',[dict(path=k,round=i+1,intensity=v,
              **{f'g{n}':x for n,x in enumerate(TABLES[k][i])})
              for k,path in PATHS.items() for i,v in enumerate(path)])
    old.write(dest/'orders.csv',list(old.fixed_orders()))
    traces = list(old.reprice())
    old.write(dest/'scores.csv.gz',traces)
    old.write(dest/'summary.csv',list(old.summarize(traces)))
    # Reuse the previously verified 100,000 adaptive games without re-sampling.
    prior = list(read(source/'full.csv.gz'))
    jobs = [(path,s) for start in SETS.values() for path in PATHS
            if start==SETS['new'] or path.startswith('DE_')
            for s in range(start,start+10000,100)]
    with Pool(6) as pool:
        fixed = [row for batch in pool.imap(fixed_batch,[s for start in SETS.values()
                 for s in range(start,start+10000,100)]) for row in batch]
        old.write(dest/'fixed.csv.gz',fixed)
        extra = [row for batch in pool.imap(full_deck.block,jobs) for row in batch]
    assert len(extra)==180000 and len(fixed)==40000 and len(prior)==100000
    old.write(dest/'full.csv.gz',prior+extra)
    files = [HERE/'design.md',HERE/'simulate.py',source/'manifest.json']
    manifest = dict(version='grid_v2',model=old.game.VERSION,python=platform.python_version(),
                    anchors_g_MJ=ANCHORS, fractions_percent=old.SHARES, factors_g_kWh=PATHS,
                    first_seeds=SETS,deals_per_set=10000,pass_probability=.05,
                    new_adaptive_starts=len(extra),new_fixed_starts=20000,
                    inputs={str(p.relative_to(STUDY)):old.sha(p) for p in files},
                    outputs={p.name:old.sha(p) for p in sorted(dest.iterdir())})
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Archived 200,000 additional starts and the matched reference observations.')


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results')
