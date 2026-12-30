"""Generate identical cooperative offers and decisions for the EU-27 sensitivity analysis."""
import ctypes as ct
from pathlib import Path
import random
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1] / 'klimsta_v1_1_0'
sys.path.insert(0, str(MODEL))
import game

BOARD = game.BOARD
IDS = list(game.CARDS)
RULES = ('random', 'decarbonizer', 'insulator', 'electrician', 'people_pleaser', 'budget_check')
FIELDS = ('points', 'complete', 'buys', 'budget', 'heat', 'pump_round', 'rounds', 'peak', 'imports')
COP = (2, 2.5, 3.333, 4.54545, 6.66)
SHARES = {'fast': (100, 50, 30, 15), 'slow': (100, 80, 60, 40)}
SEEDS = {'original': 2100000, 'check': 5100000}
N = 10000
STEPS = ['grid', 'common', 'climate', 'pv']


def countries():
    df = pd.read_csv(HERE / 'inputs/countries.csv', index_col='iso')
    df['hdd'] = df.filter(regex='^hdd_').mean(axis=1).round(3)
    df['yield_kwh_kwp'] = df.filter(regex='^pv_').mean(axis=1).round(5)
    df['k'] = df.hdd / df.loc['AT', 'hdd']
    df['solar'] = df.yield_kwh_kwp / df.loc['AT', 'yield_kwh_kwp']
    df['intensity'] = (3.6 * df.g_per_MJ).round(2)
    assert len(df)==27 and df.index.is_unique and not df.isna().any().any()
    return df[['name','g_per_MJ','intensity','hdd','k','yield_kwh_kwp','solar']]


def tables(row=None, pace='fast', step='grid'):
    assert step in STEPS
    k = row.k if step in ('climate','pv') else 1.0
    solar = row.solar if step=='pv' else 1.0
    factors = SHARES[pace] if row is None else [round(row.g_per_MJ*3.6*x/100) for x in SHARES[pace]]
    heat = [[round(k*x) for x in levels] for levels in BOARD['heating_vp']]
    hp = BOARD['hp_grid'] if step=='grid' else [
        [round(k*(200-20*w)/(5*cop)) for w in range(10)] for cop in COP]
    grid = [[round(f*g/40) for g in range(64)] for f in factors]
    if row is None:  # Keep the print exception at round 3, import 18 (13 points).
        for target, original in zip(grid, BOARD['grid_vp']):
            target[:36] = original
    bill = [-((3*g+10)//20) for g in range(64)]
    assert bill[:36]==BOARD['grid_budget'] and 13+np.max(hp)<64
    production = [round(solar*v) for v in range(10)]
    credit = [[[v//2+min(v,s), v//2+s] for s in range(10)] for v in production]
    return dict(factors=factors, k=k, solar=solar, heating_vp=heat, hp_grid=hp, grid_vp=grid,
                heating_budget=BOARD['heating_budget'], grid_budget=bill, credit=credit,
                production=production)


def cards():
    slots = sorted({c['slot'] for c in game.CARDS.values() if not c['slot'].startswith('*')})
    assert len(slots)==6 and len(IDS)==56
    tracks = ['ws','efficiency','demand','pv','storage','satisfaction','operating']
    def mask(names):
        return sum(1 << IDS.index(x) for x in names)
    data = []
    for c in game.CARDS.values():
        data.append([c['cost'], game.HEAT.index(c['heat']) if c['heat'] else -1,
                     slots.index(c['slot']) if c['slot'] in slots else -1,
                     mask(c['requires_any']), mask(c['excludes']), c['min_ws'], c['instant'],
                     *(c[t] for t in tracks)])
    return np.array(data, dtype=np.int64)


def streams(start, n=N):
    if sys.version_info[:3] != (3,13,6) or sys.implementation.name!='cpython':
        raise RuntimeError('Use CPython 3.13.6 for exact replay of the archived seeds.')
    indices = {card:i for i,card in enumerate(IDS)}
    values = np.empty((n, 48+52+512), dtype=np.uint8)
    for i,seed in enumerate(range(start,start+n)):
        passes = random.Random(f'pass:{seed}')
        choices = random.Random(f'choice:{seed}')
        values[i,:48] = [indices[c] for hand in game.deal(seed) for c in hand]
        values[i,48:100] = [passes.random()<.05 for _ in range(52)]
        values[i,100:] = [choices.getrandbits(8) for _ in range(512)]
    return values


def compile_replay():
    with tempfile.TemporaryDirectory() as folder:
        lib = Path(folder)/'replay.so'
        subprocess.run(['g++','-std=c++17','-Wall','-O3','-fPIC','-shared','-fopenmp',
                        str(HERE/'replay.cpp'),'-o',str(lib)],check=True)
        run = ct.CDLL(str(lib)).run
    def ptr(dtype):
        return np.ctypeslib.ndpointer(dtype, flags='C_CONTIGUOUS')
    run.argtypes = [ct.c_int,ptr(np.int64),ptr(np.int32),ct.c_uint64,ptr(np.uint8),ptr(np.int32)]
    run.restype = None
    deck = cards()
    flex = 1 << IDS.index('flexible_battery_charging')
    def simulate(b, draws):
        future = np.cumsum(b['grid_vp'][::-1], axis=0)[::-1]
        parts = [b['heating_vp'],b['hp_grid'],b['grid_vp'],future,
                 b['heating_budget'],b['grid_budget'],b['credit']]
        params = np.concatenate([np.ravel(x) for x in parts]).astype(np.int32)
        assert params.size==926 and draws.shape==(len(draws),612) and deck.shape==(56,14)
        result = np.empty((len(RULES),len(draws),len(FIELDS)), dtype=np.int32)
        run(len(draws),deck,params,flex,draws,result)
        return result
    return simulate
