"""Heat-pump extension. Run in its own Python process, from study_1."""
import csv
import gzip
import hashlib
import io
import json
import platform
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
MODEL = STUDY.parent / 'klimsta_v1_1_0'
sys.path.insert(0, str(MODEL))
import game

CARDS = game.CARDS
PUMPS = [k for k, c in CARDS.items() if c['heat'] == 'WP']
INSULATION = [k for k, c in CARDS.items() if c['slot'] == 'Dämmung']
AIR = 'decentralized_air_source_heat_pump'
STANDARD = 'insulation_standard_fossil'
SEEDS = range(2100000, 2110000)
# Insulation-first rules never incur the early surcharge, so reuse their reference rows.
RULES = [('early', 0), ('insulate', 0), ('next_round', 0), ('early', 1), ('early', 2)]


def play(plan, initial=0):
    """Offer the specified purchases with disjoint fillers. Ignore all fillers."""
    used = {c for cards in plan for c in cards}
    spare = iter(c for c in CARDS if c not in used)
    hands = [list(cards) + [next(spare) for _ in range(12-len(cards))] for cards in plan]
    g = game.Game(hands)
    g.tracks["ws"] = initial
    for cards in plan:
        for cid in cards:
            if cid not in g.choices():
                assert CARDS[cid]['cost'] > g.budget
                return None
            g.play(cid)
        g.end_round()
        assert g.budget >= 0
    assert g.completed
    return g


def orders():
    """Positive saved points favour an earlier pump. Retain one-sided offers."""
    for initial, r, pump, ins in product(range(5), (1, 2, 3), PUMPS, INSULATION):
        def sequence(a, b):
            return play([()]*(r-1) + [(a,), (b,)] + [()]*(3-r), initial)
        a, b = sequence(pump, ins), sequence(ins, pump)
        row = dict(initial=initial, first_round=r, pump=pump, insulation=ins, gain=CARDS[ins]['ws'],
                   efficiency=CARDS[pump]['efficiency'], pump_first=a.vp if a else '',
                   pump_funds=a.budget if a else '',
                   insulation_first='', insulation_funds='', saved='', gas='', extra_grid='',
                   extra_units='', crossover_g='')
        if a is None or b is None:
            assert b is None and r == 1 and CARDS[ins]['cost'] > game.BOARD['start_budget']
        else:
            assert (a.active, a.heat, a.slots, a.tracks) == (b.active, b.heat, b.slots, b.tracks)
            first, second = a.rounds[r-1], b.rounds[r-1]
            gas = second['emissions']['heating'] - first['emissions']['heating']
            grid = first['emissions']['grid'] - second['emissions']['grid']
            units = first['grid_import'] - second['grid_import']
            # Installation points cancel, even when the cards have different entries.
            assert b.vp - a.vp == gas - grid
            assert units == sum(x['grid_import']-y['grid_import'] for x,y in zip(a.rounds,b.rounds))
            row.update(insulation_first=b.vp, insulation_funds=b.budget, saved=b.vp-a.vp,
                       gas=gas, extra_grid=grid, extra_units=units, crossover_g=1000*gas/(25*units))
        yield row


def examples():
    for name, first, second in [('together', (AIR, STANDARD), ()), ('early', (AIR,), (STANDARD,)),
                                ('insulate', (STANDARD,), (AIR,)), ('pump_only', (AIR,), ())]:
        g = play([first, second, (), ()])
        if name == 'together':
            inverse = play([first[::-1], (), (), ()])
            assert (g.vp, g.budget) == (inverse.vp, inverse.budget)
        for t in g.rounds:
            yield dict(path=name, round=t['round'], imports=t['grid_import'], **t['emissions'],
                       points=t['round_vp'], cumulative=t['vp'], funds=t['budget'])


def policy(hands, rule, surcharge=0):
    """One offer-order scan per unfilled category. Settle even after both purchases."""
    g = game.Game(hands)
    bought = {}
    paid = 0
    order = ('pump', 'insulation') if rule == 'early' else ('insulation', 'pump')
    for r in range(1, 5):
        initial = g.tracks['ws']
        for group in order:
            if group in bought:
                continue
            extra = 0
            choices = INSULATION
            if group == 'pump':
                if rule == 'insulate' and g.tracks['ws'] < 3:
                    continue
                if rule == 'next_round' and initial < 3:
                    continue
                choices = PUMPS
                if g.tracks['ws'] < 3:
                    extra = surcharge
            cid = next((k for k in g.choices()
                        if k in choices and CARDS[k]['cost'] + extra <= g.budget), None)
            if cid:
                g.play(cid)
                g.budget -= extra
                paid += extra
                assert g.budget >= 0
                bought[group] = (cid, r)
        g.end_round()
        assert g.budget >= 0
    assert g.completed
    pump, pr = bought.get('pump', ('', 0))
    ins, ir = bought.get('insulation', ('', 0))
    return dict(rule=rule, surcharge=surcharge, paid=paid, pump=pump, pump_round=pr,
                insulation=ins, insulation_round=ir, funds=g.budget, points=g.vp)


def deals():
    for seed in SEEDS:
        hands = game.deal(seed)
        for rule, surcharge in RULES:
            yield dict(seed=seed, **policy(hands, rule, surcharge))


def write(stream, rows):
    first = next(rows)
    writer = csv.DictWriter(stream, fieldnames=first.keys(), lineterminator='\n')
    writer.writeheader()
    writer.writerow(first)
    writer.writerows(rows)


def sha(path):
    data = gzip.decompress(path.read_bytes()) if path.suffix == '.gz' else path.read_text(encoding='utf8').encode()
    return hashlib.sha256(data).hexdigest()


def run(dest):
    if platform.python_version() != '3.13.6' or not __debug__:
        raise SystemExit('Use Python 3.13.6 without optimisation for the archived replay.')
    baseline = json.loads((STUDY/'results/manifest.json').read_text())
    for name, digest in baseline['inputs'].items():
        if (MODEL/name).is_file():
            assert sha(MODEL/name) == digest
    assert len(PUMPS) == 5 and len(INSULATION) == 6
    dest.mkdir(exist_ok=False)
    original = game.BOARD
    try:
        for mode in ('printed', 'common'):
            if mode == 'common':
                hp = [[round((200-20*w)/(5*cop)) for w in range(10)]
                      for cop in (2, 2.5, 3.333, 4.54545, 6.66)]
                game.BOARD = dict(original, hp_grid=hp)
            for name, rows in [('orders', orders()), ('example', examples())]:
                with (dest/f'{name}_{mode}.csv').open('w', encoding='utf8', newline='') as f:
                    write(f, rows)
    finally:
        game.BOARD = original
    with (dest/'deals.csv.gz').open('wb') as raw, gzip.GzipFile(
            filename='', mode='wb', fileobj=raw, mtime=0) as z, io.TextIOWrapper(z, encoding='utf8', newline='') as f:
        write(f, deals())
    inputs = [HERE/'simulate.py', HERE/'design.md', STUDY/'results/manifest.json']
    meta = dict(version='heat_pump_v1', model=game.VERSION, python=platform.python_version(),
                seeds=[SEEDS.start, SEEDS.stop-1], rules_and_surcharges=RULES, pass_probability=0,
                additional_starts=len(SEEDS)*len(RULES), initial_levels=list(range(5)), constructed_pairs_per_level=90,
                inputs={str(p.relative_to(STUDY)):sha(p) for p in inputs},
                uncompressed_sha256={p.name:sha(p) for p in sorted(dest.iterdir())})
    (dest/'manifest.json').write_text(json.dumps(meta, indent=2)+'\n', encoding='utf8')
    print(dest, meta['additional_starts'], 'matched policy starts')


if __name__ == '__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results')
