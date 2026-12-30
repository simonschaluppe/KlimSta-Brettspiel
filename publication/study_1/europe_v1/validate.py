"""Cross-check the fast replay against archived runs and the Python engine."""
from contextlib import contextmanager
from itertools import combinations, product
import numpy as np
import pandas as pd
from replay import BOARD, HERE, RULES, N, SEEDS, IDS, COP, FIELDS, game, tables

STUDY = HERE.parent
GRID = STUDY / 'grid_v2/results'


def baseline(engine, draws):
    ref = pd.read_csv(STUDY / 'results/starts.csv.gz')
    ref = ref[(ref['mode']=='cooperative') & (ref.p==.05)]
    printed = engine(tables(), draws)
    for rule, result in zip(RULES, printed):
        rows = ref[ref.policy==rule].sort_values('seed')
        assert rows.seed.tolist()==list(range(SEEDS['original'], SEEDS['original']+N))
        expected = rows.assign(heat=rows.heat.map(game.HEAT.index), points=rows.score_to_stop)
        np.testing.assert_array_equal(result[:,[0,1,2,3,4,6]], expected[list(FIELDS[:5])+['rounds']])
    assert np.count_nonzero((printed[0,:,0]<300) & (printed[0,:,1]==1))==3242
    print('Printed baseline: all 60,000 trajectories agree.')
    full = pd.read_csv(GRID / 'full.csv.gz')
    fixed = pd.read_csv(GRID / 'fixed.csv.gz')
    return full[full.seed<2110000], fixed[fixed.seed<2110000]


def prior_paths(rows, iso, pace, run):
    full, fixed = rows
    path = iso+'_'+pace
    for rule in ['random','insulator','decarbonizer','budget_check']:
        x = run[RULES.index(rule)]
        if rule in ('random','insulator'):
            ref = fixed[fixed.rule==rule].sort_values('seed')
            np.testing.assert_array_equal(x[:,[0,1,3]],ref[[path,'completed','budget']])
        else:
            ref = full[(full.path==path)&(full.rule==rule)].sort_values('seed')
            ref = ref.assign(heat=ref.heat.map(game.HEAT.index))
            np.testing.assert_array_equal(x[:,[0,1,3,4,5]],
                ref[['points_to_stop','completed','budget','heat','pump_round']])
        assert ref.seed.tolist()==list(range(SEEDS['original'], SEEDS['original']+N))


@contextmanager
def python_model(b):
    # Only in the isolated verification process. Keep original markers for play/preview.
    original = game.Game.balance
    def balance(self, r):
        marker = self.tracks['pv']
        self.tracks['pv'] = b['production'][marker]
        try:
            return original(self, r)
        finally:
            self.tracks['pv'] = marker
    try:
        game.BOARD = dict(BOARD, **{k:b[k] for k in ('hp_grid','grid_vp','grid_budget','heating_vp')})
        game.BOARD['production_grid'] = [-(v//2) for v in range(max(b['production'])+1)]
        game.Game.balance = balance
        yield
    finally:
        game.BOARD = BOARD
        game.Game.balance = original


def check_sample(b, start, run):
    with python_model(b):
        for result,rule in zip(run,RULES):
            for i in [0, 359, N-1]:
                g = game.simulate(start+i, rule)
                imports = [r['grid_import'] for r in g.rounds]
                pump = next((r['round'] for r in g.rounds if r['heat']=='WP'), 0)
                expected = [g.vp, int(g.completed), sum(len(r['played']) for r in g.rounds),
                            g.budget, game.HEAT.index(g.heat), pump, len(imports),
                            max(imports), sum(imports)]
                np.testing.assert_array_equal(result[i],expected)


def forced(first, second, i, j):
    spare = iter(c for c in IDS if c not in (first,second))
    plan = {i:first, j:second}
    hands = []
    for r in range(4):
        hand = [plan[r]] if r in plan else []
        hands.append(hand+[next(spare) for _ in range(12-len(hand))])
    g = game.Game(hands)
    for r in range(4):
        if r in plan:
            if plan[r] not in g.choices():
                assert game.CARDS[plan[r]]['cost']>g.budget
                return None
            g.play(plan[r])
        g.end_round()
        if g.budget<0:
            return None
    return g


def orders(b, step, iso, pace):
    pumps = [c for c in IDS if game.CARDS[c]['heat']=='WP']
    insulation = [c for c in IDS if game.CARDS[c]['slot']=='Dämmung']
    with python_model(b):
        for (i,j),pump,ins in product(combinations(range(4),2),pumps,insulation):
            a, z = forced(pump,ins,i,j), forced(ins,pump,i,j)
            level, w = game.CARDS[pump]['efficiency'], game.CARDS[ins]['ws']
            row = dict(step=step, iso=iso, pace=pace, first=i+1, second=j+1, pump=pump,
                       insulation=ins, gain=w, level=level, pump_first=a.vp if a else None,
                       insulation_first=z.vp if z else None)
            if a and z:
                assert (a.active,a.tracks,a.heat)==(z.active,z.tracks,z.heat)
                hp = b['hp_grid'][level-1][0]
                gas = b['heating_vp'][0][w]
                grid = sum(t[8+hp]-t[8] for t in b['grid_vp'][i:j])
                assert z.vp-a.vp==(j-i)*gas-grid
                # Continuous comparison removes heat, HP and grid rounding. Keep integer path factors.
                q0 = (180 if step=='grid' else 200)*b['k']
                raw = (j-i)*b['k']*(200-20*w)-q0/(5*COP[level-1])*sum(b['factors'][i:j])/40
                row.update(saved=z.vp-a.vp, raw_saved=round(raw,6), avoided=(j-i)*gas, extra=grid)
            yield row
