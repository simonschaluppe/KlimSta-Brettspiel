"""Summarise the independent heat-pump experiment without importing a game module."""
import gzip
import hashlib
import json
from itertools import product
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
RESULTS = HERE / 'results'
BOARD = json.loads((HERE.parent.parent/'klimsta_v1_1_0/board.json').read_text())
LABELS = {('early', 0): 'Pump priority', ('insulate', 0): 'Insulation first',
          ('next_round', 0): 'Wait one round', ('early', 1): 'Pump priority (+1)',
          ('early', 2): 'Pump priority (+2)'}


def verify(folder):
    meta = json.loads((folder/'manifest.json').read_text())
    for name, digest in meta['uncompressed_sha256'].items():
        path = folder / name
        raw = gzip.decompress(path.read_bytes()) if path.suffix == '.gz' else path.read_text().encode()
        assert hashlib.sha256(raw).hexdigest() == digest, name
    for name, digest in meta['inputs'].items():
        assert hashlib.sha256((HERE.parent/name).read_text(encoding='utf8').encode()).hexdigest() == digest, name


def by_rule(deals, threshold=300):
    """Paired differences against insulation first with same-round purchases allowed."""
    flags = deals.assign(met=deals.points.lt(threshold)).pivot(
        index='seed', columns=['rule','surcharge'], values='met')
    assert set(flags) == set(LABELS) and flags.notna().all().all()
    base = flags['insulate', 0].astype(int)
    out = []
    for (rule, fee), label in LABELS.items():
        g = deals[(deals.rule == rule) & (deals.surcharge == fee)]
        diff = flags[rule, fee].astype(int) - base
        delta, half = 100*diff.mean(), 196*diff.sem()
        out.append(dict(rule=rule, surcharge=fee, label=label, starts=len(g),
                        pump_r1=g.pump_round.eq(1).sum(), pump_ever=g.pump_round.gt(0).sum(),
                        both=g[['pump','insulation']].notna().all(axis=1).sum(),
                        paid_extra=g.paid.gt(0).sum(), mean_points=g.points.mean(),
                        target=g.points.lt(threshold).sum(), gained=diff.gt(0).sum(),
                        lost=diff.lt(0).sum(), difference_pp=delta, lo=delta-half, hi=delta+half))
    return pd.DataFrame(out)


def grid_test(w, gain, level, table='printed'):
    """Only the operating gap matters. The same two installation entries cancel."""
    if w not in range(5) or gain not in (3,4,5) or level not in (1,2):
        raise ValueError('Use initial protection 0–4, gain 3–5 and efficiency 1–2.')
    cop = (2, 2.5)[level-1]
    units = {'printed': BOARD['hp_grid'][level-1][w],
             'common': round((200-20*w)/(5*cop))}[table]
    gas = BOARD['heating_vp'][0][w+gain]
    return dict(table=table, initial=w, gain=gain, efficiency=level, cop=cop, gas=gas,
                extra_units=units, crossover_g=1000*gas/(25*units))


def summarize(folder=RESULTS):
    verify(folder)
    deals = pd.read_csv(folder/'deals.csv.gz')
    assert deals.funds.ge(0).all() and set(deals.seed) == set(range(2100000,2110000))
    stats = by_rule(deals)
    grid = pd.DataFrame(grid_test(*x) for x in product(range(5), (3,4,5), (1,2), ('printed','common')))
    counts = []
    for table in ('printed','common'):
        orders = pd.read_csv(folder/f'orders_{table}.csv')
        matched = orders.dropna(subset=['saved'])
        check = matched.merge(grid[grid.table == table],
                              on=['initial','gain','efficiency'], how='left', validate='many_to_one')
        assert (check.crossover_g_x - check.crossover_g_y).abs().max() < 1e-8
        assert check.crossover_g_y.notna().all()
        for w, g in matched.groupby('initial'):
            x, y = g.pump_first.lt(300), g.insulation_first.lt(300)
            counts.append(dict(table=table, initial=w, cases=orders.initial.eq(w).sum(), paired=len(g),
                               pump_better=g.saved.gt(0).sum(), ties=g.saved.eq(0).sum(),
                               insulation_better=g.saved.lt(0).sum(), min_saved=g.saved.min(),
                               max_saved=g.saved.max(), both=(x & y).sum(), pump_only=(x & ~y).sum(),
                               insulation_only=(~x & y).sum(), neither=(~x & ~y).sum()))
    for name, data in [('summary', stats), ('grid', grid), ('order_summary', pd.DataFrame(counts))]:
        data.to_csv(folder/f'{name}.csv', index=False, float_format='%.6f', lineterminator='\n')


if __name__ == '__main__':
    import sys
    summarize(Path(sys.argv[1]) if len(sys.argv)>1 else RESULTS)
