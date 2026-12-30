"""Recalculate the last grid lookup. Run in a fresh process, outside the original study."""
import csv
import gzip
import hashlib
import io
import json
import platform
import sys
from itertools import combinations, product
from pathlib import Path
from statistics import mean, stdev
from math import sqrt

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
from heat_pump_v1.simulate import MODEL, PUMPS, INSULATION, CARDS, play, game

HP = STUDY/'heat_pump_v1'/'results'
BOARD = game.BOARD
ANCHORS = {'AT': 43.8, 'PL': 174.8}   # g CO2e/MJ in 2023
SHARES = {'fast': [100, 50, 30, 15], 'slow': [100, 80, 60, 40]}
PATHS = {'board': SHARES['fast']}
for country, anchor in ANCHORS.items():
    for pace, shares in SHARES.items():
        PATHS[country+'_'+pace] = [round(anchor*3.6*x/100) for x in shares]


def lookup(factors):
    if len(factors) != 4 or min(factors) < 0:
        raise ValueError('Supply four non-negative intensities in g CO2e/kWh.')
    return [[round(units*factor/40) for units in range(36)] for factor in factors]


TABLES = {k:lookup(v) for k,v in PATHS.items()}
TABLES['board'] = BOARD['grid_vp']


def score(imports, other_points, table):
    return other_points + sum(row[g] for row,g in zip(table,imports,strict=True))


def fixed_orders():
    # Keep card identity fixed within each reversal. Refresh every settlement for each grid.
    common = [[round((200-20*w)/(5*cop)) for w in range(10)] for cop in (2,2.5,3.333,4.54545,6.66)]
    try:
        for demand, hp in [('printed',BOARD['hp_grid']),('common',common)]:
            for path, table in TABLES.items():
                game.BOARD = dict(BOARD, hp_grid=hp, grid_vp=table)
                for (i,j), pump, ins in product(combinations(range(4),2), PUMPS, INSULATION):
                    def run(first, second):
                        plan = [()]*4
                        plan[i], plan[j] = (first,), (second,)
                        return play(plan)
                    a, b = run(pump,ins), run(ins,pump)
                    row = dict(demand=demand, path=path, first=i+1, second=j+1, pump=pump,
                               insulation=ins, gain=CARDS[ins]['ws'], level=CARDS[pump]['efficiency'],
                               pump_first=a.vp if a else '', insulation_first=b.vp if b else '',
                               saved='', gas_avoided='', grid_added='', continuous='')
                    if a is None or b is None:
                        assert b is None and i==0 and CARDS[ins]['cost']==4
                    else:
                        assert (a.active,a.slots,a.tracks,a.heat)==(b.active,b.slots,b.tracks,b.heat)
                        units = hp[row['level']-1][0]
                        gas = 200-20*row['gain']
                        extra = sum(table[t][8+units]-table[t][8] for t in range(i,j))
                        assert b.vp-a.vp == (j-i)*gas-extra
                        cont = sum(gas-units*PATHS[path][t]/40 for t in range(i,j))
                        row.update(saved=b.vp-a.vp, gas_avoided=(j-i)*gas,
                                   grid_added=extra, continuous=round(cont,6))
                    yield row
    finally:
        game.BOARD = BOARD


def reprice():
    assert game.BOARD is BOARD
    with gzip.open(HP/'deals.csv.gz','rt') as stream:
        for row in csv.DictReader(stream):
            if int(row['surcharge']):
                continue
            g = game.Game(seed=int(row['seed']))
            order = ('pump','insulation') if row['rule']=='early' else ('insulation','pump')
            for r in range(1,5):
                for key in order:
                    if int(row[key+'_round'])==r:
                        g.play(row[key])
                g.end_round()
            assert g.completed and g.budget==int(row['funds']) and g.vp==int(row['points'])
            imports = [t['grid_import'] for t in g.rounds]
            other = g.vp-sum(t['emissions']['grid'] for t in g.rounds)
            scores = {path:score(imports,other,table) for path,table in TABLES.items()}
            assert scores['board'] == g.vp
            yield dict(seed=int(row['seed']), rule=row['rule'], other=other,
                       **{f'grid_{i}':v for i,v in enumerate(imports,1)}, **scores)


def summarize(traces):
    scores = {rule:{r['seed']:r for r in traces if r['rule']==rule}
              for rule in ('early','insulate','next_round')}
    base = scores['insulate']
    for path in PATHS:
        for rule, group in scores.items():
            assert group.keys()==base.keys() and len(group)==10000
            vals = [r[path] for r in group.values()]
            # Positive means the named rule saved points relative to insulation first.
            d = [base[k][path]-r[path] for k,r in group.items()]
            half = 1.96*stdev(d)/sqrt(len(d))
            yield dict(path=path,rule=rule,n=len(group),mean=mean(vals),minimum=min(vals),
                       below300=sum(v<300 for v in vals),mean_saved=mean(d),
                       lo=round(mean(d)-half,5),hi=round(mean(d)+half,5),
                       lower=sum(x>0 for x in d),tied=d.count(0),higher=sum(x<0 for x in d))


def write(dest, rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = stream.getvalue().encode()
    dest.write_bytes(gzip.compress(data,mtime=0) if dest.suffix=='.gz' else data)


def sha(path):
    data = gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_text(encoding='utf8').encode()
    return hashlib.sha256(data).hexdigest()


def generate(dest):
    if platform.python_version()!='3.13.6' or not __debug__:
        raise SystemExit('Use Python 3.13.6 without optimisation for exact replay.')
    for folder in (STUDY/'results',HP):
        meta = json.loads((folder/'manifest.json').read_text())
        for name,value in meta['inputs'].items():
            f = MODEL/name if folder != HP and (MODEL/name).is_file() else STUDY/name
            assert sha(f)==value, f
    assert sha(HP/'deals.csv.gz')==meta['uncompressed_sha256']['deals.csv.gz']
    dest.mkdir(exist_ok=False)
    write(dest/'lookup.csv',[dict(path=k, round=i+1, intensity=v, **{f'g{n}':x for n,x in enumerate(TABLES[k][i])})
                             for k,path in PATHS.items() for i,v in enumerate(path)])
    write(dest/'orders.csv',list(fixed_orders()))
    traces = list(reprice())
    write(dest/'scores.csv.gz',traces)
    write(dest/'summary.csv',list(summarize(traces)))
    files = [HERE/'design.md', HERE/'run_grid.py', STUDY/'results/manifest.json', HP/'manifest.json']
    meta = dict(version='grid_v1', model=game.VERSION, python=platform.python_version(), anchors_g_MJ=ANCHORS,
                shares_pct=SHARES, factors_g_kWh=PATHS, repriced=len(traces), new_sampled_deals=0,
                inputs={str(p.relative_to(STUDY)):sha(p) for p in files},
                outputs={p.name:sha(p) for p in sorted(dest.iterdir())})
    (dest/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('Repriced',len(traces),'archived paths across',len(PATHS),'grids.')


if __name__ == '__main__':
    generate(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results')
