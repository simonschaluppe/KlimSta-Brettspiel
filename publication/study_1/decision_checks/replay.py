"""Exploratory paired decisions on the existing deals. Run in a fresh process."""
import argparse
import csv
import gzip
import hashlib
import io
import os
from multiprocessing import Pool
from pathlib import Path
import random
import sys

sys.dont_write_bytecode = True
os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / 'europe_v3'))
from experiment import SAMPLES, climates, compile_engine, schedules, v1

game = v1.game
N = 10000
EXAMPLE = 2100724
FINANCE = {'original': 2100000, 'additional': 7100000}


def save(folder, name, columns, rows, write):
    path = folder / name
    buf = io.StringIO(newline='')
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(columns)
    writer.writerows(rows)
    data = buf.getvalue().encode()
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(data, mtime=0) if name.endswith('.gz') else data)
    else:
        stored = gzip.decompress(path.read_bytes()) if name.endswith('.gz') else path.read_bytes()
        assert stored == data, name
    print(name, len(rows), 'rows, decoded SHA256', hashlib.sha256(data).hexdigest(), flush=True)


class Veto(game.Policy):
    def gain(self, cid, state):
        return 0 if cid == 'green_gas' else super().gain(cid, state)


def policy(name, seed):
    if name == 'screen':
        return game.Policy('budget_check', game.CARDS, seed)
    return Veto('decarbonizer', game.CARDS, seed)


def play(seed, rule, offset=0):
    """Use the cooperative loop, keeping hands fixed when resampling passes and ties."""
    state = game.Game(seed=seed)
    agent = policy(rule, seed + offset)
    passes = random.Random(f'pass:{seed + offset}')
    while not state.finished:
        while (options := state.choices()) and passes.random() >= .05:
            card = agent.choose(options, state)
            if card is None:
                break
            state.play(card)
        state.end_round()
    return state


def best(agent, state):
    ranks = {c: (agent.gain(c, state), -game.CARDS[c]['cost']) for c in state.choices()}
    maximum = max(ranks.values(), default=(0, 0))
    return frozenset(c for c, value in ranks.items() if maximum[0] > 0 and value == maximum)


def first_set_difference(seed, seq):
    """Compare before each pass draw, including decisions ending a round."""
    state = game.Game(seed=seed)
    screen, veto = policy('screen', seed), policy('veto', seed)
    for r, purchases in enumerate(seq, 1):
        for card in (*purchases, None):
            top = best(screen, state)
            if top != best(veto, state):
                return r, state.heat
            if card is not None:
                assert card in top
                state.play(card)
        state.end_round()
    return 0, ''


def sequence(state):
    return tuple(r['played'] for r in state.rounds)


def compare(seed):
    a, b = [play(seed, rule) for rule in ('screen', 'veto')]
    x, y = sequence(a), sequence(b)
    r = next((i for i, (s, t) in enumerate(zip(x, y), 1) if s != t), 0)
    assert (r == 0) == (x == y)
    first, heat = first_set_difference(seed, x)
    if r:
        assert 0 < first <= r
    hand = game.deal(seed)[0]
    selected = 'district_heating_connection' in hand and not any(game.CARDS[c]['heat'] == 'WP' for c in hand)
    order = x != y and [sorted(h) for h in x] == [sorted(h) for h in y]
    u, v = [sequence(play(seed, rule, 20000000)) for rule in ('screen', 'veto')]
    win_a, win_b = [z.completed and z.vp < 300 for z in (a, b)]
    return (seed, int(selected), r, first, heat, int(win_a), int(win_b), int(order),
            int(any('green_gas' in h for h in x)), int(a.vp == b.vp and a.completed and b.completed),
            int(x == u), int(y == v), int(x == v), int(u == v), a.vp, b.vp, a.heat, b.heat)


def worked_deal():
    rows = []
    for name in ('screen', 'veto'):
        s = play(EXAMPLE, name)
        state = game.Game(seed=EXAMPLE)
        assert s.completed and s.vp == 31
        for r, hand in enumerate(sequence(s), 1):
            for i, card in enumerate(hand, 1):
                state.play(card)
                income = state.balance(r-1)[1]
                closing = state.budget + sum(income.values())
                rows.append([EXAMPLE, name, r, i, card, state.budget, income['heating'],
                             income['grid'], income['satisfaction'], closing])
            state.end_round()
            assert state.rounds[-1] == s.rounds[r-1]
    return rows


def finance(folder, write):
    cols = ('sample seed selected first_difference first_set heat_at_set screen_win veto_win '
            'order_only green_gas equal_score screen_repeat veto_repeat cross_repeat rematched '
            'screen_points veto_points screen_heat veto_heat').split()
    rows = []
    with Pool(int(os.environ.get('REPLAY_WORKERS', '4'))) as pool:
        for sample, start in FINANCE.items():
            runs = pool.imap(compare, range(start, start + N), chunksize=50)
            rows.extend((sample, *v) for v in runs)
    df = pd.DataFrame(rows, columns=cols)
    base = pd.read_csv(STUDY / 'results/starts.csv.gz')
    screen = base.query("policy=='budget_check' and mode=='cooperative' and p==0.05").sort_values('seed')
    primary = df.query("sample=='original'")
    assert np.array_equal(screen.seed, primary.seed)
    assert np.array_equal(screen.score_to_stop, primary.screen_points)
    assert np.array_equal(screen.heat, primary.screen_heat)
    assert np.array_equal((screen.complete == 1) & (screen.score_to_stop < 300), primary.screen_win)
    save(folder, 'decisions.csv.gz', cols, rows, write)
    save(folder, 'deal_2100724.csv', 'seed policy round step card cash heat grid satisfaction if_stop'.split(),
         worked_deal(), write)


def draws(start):
    # The original generator pins its Python version. Require every ordinary
    # and controlled digest to match before accepting a compatible stream.
    idx = {c: i for i, c in enumerate(v1.IDS)}
    out = np.empty((N, 612), dtype=np.uint8)
    for i, seed in enumerate(range(start, start + N)):
        toss = random.Random(f'pass:{seed}')
        choose = random.Random(f'choice:{seed}')
        out[i, :48] = [idx[c] for hand in game.deal(seed) for c in hand]
        out[i, 48:100] = [toss.random() < .05 for _ in range(52)]
        out[i, 100:] = [choose.getrandbits(8) for _ in range(512)]
    return out


def digest(a):
    return hashlib.sha256(a.astype('<i4').tobytes()).hexdigest()


def offers(folder, write):
    src = STUDY / 'europe_v3/results'
    scores = pd.read_csv(src / 'scores.csv').set_index(['sample', 'iso', 'pace', 'rule'])
    expected = pd.read_csv(src / 'offers.csv').set_index(['sample', 'iso', 'pace', 'cell'])
    simulate = compile_engine()
    for sample, start in SAMPLES.items():
        raw = draws(start)
        valid, arms = schedules(start, raw)
        totals = {'n': np.zeros(N, dtype=np.int64)}
        for rule in ('fabric', 'opening'):
            for arm in ['dealt', *arms, 'toward_rule', 'toward_horizon']:
                totals[rule + '_' + arm] = np.zeros(N, dtype=np.int64)
        for iso, row in climates().query('included').iterrows():
            for pace in v1.SHARES:
                board = v1.tables(row, pace, 'pv')
                key = (sample, iso, pace)
                ordinary = simulate(board, raw, 3)
                for k, x in ordinary.items():
                    assert digest(x) == scores.loc[(*key, k), 'sha256']
                a = ordinary['horizon']
                take = (a[:, 13] == 1) & np.isin(a[:, 14], [1, 2, 3]) & valid
                totals['n'][take] += 1
                gaps = {}
                for name in ['dealt', *arms]:
                    if name == 'dealt':
                        z = {k: v[take] for k, v in ordinary.items()}
                    else:
                        z = simulate(board, arms[name][take], 3)
                        assert digest(np.stack([z['horizon'], z['fabric']])) == expected.loc[(*key, name), 'sha256']
                        for k, x in z.items():
                            assert np.array_equal(x[:, 17:], ordinary[k][take, 17:])
                    assert np.array_equal(z['fabric'][:, 17:], z['opening'][:, 17:])
                    for k in ('fabric', 'opening'):
                        gaps[k, name] = z[k][:, 0] - z['horizon'][:, 0]
                        totals[k + '_' + name][take] += gaps[k, name]
                for k in ('fabric', 'opening'):
                    ref, early = gaps[k, 'neither'], gaps[k, 'both']
                    totals[k + '_toward_rule'][take] += (ref > 0) & (early < 0)
                    totals[k + '_toward_horizon'][take] += (ref < 0) & (early > 0)
        data = np.column_stack([np.arange(start, start + N), *totals.values()])
        save(folder, f'offers_{sample}.csv.gz', ['seed', *totals], data, write)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-to', type=Path, help='Regenerate results in a separate directory')
    parser.add_argument('--only', choices=['finance', 'offers'])
    args = parser.parse_args()
    for method in (finance, offers):
        if not args.only or args.only == method.__name__:
            method(args.write_to or HERE / 'results', args.write_to is not None)
