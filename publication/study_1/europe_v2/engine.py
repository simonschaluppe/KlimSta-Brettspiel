"""Shared input tables and separate implementations of the four experimental rules."""
import ctypes as ct
from pathlib import Path
from random import Random
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'europe_v1'
sys.path.insert(0,str(OLD))
import replay as v1
from validate import python_model

NEW = ('horizon','value','fabric','pair')
RULES = v1.RULES + NEW
COMPONENTS = ('heating','grid','operating','instant')
game = v1.game
INSULATION = {i for i,c in game.CARDS.items() if c['slot']==game.CARDS['insulation_standard_fossil']['slot']}


def climates():
    c = v1.countries()
    annual = pd.read_csv(HERE/'inputs/cdd.csv',index_col='iso')
    assert annual.index.equals(c.index) and annual.shape==(27,10) and annual.notna().all().all()
    c['cdd'] = annual.mean(axis=1).round(3)
    c['ratio'] = c.cdd/c.hdd
    c['included'] = c.hdd>c.cdd
    c['strict'] = c.ratio<.1
    return c


def compile_engine():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'strategies.so'
        subprocess.run(['g++','-std=c++17','-Wall','-O3','-fPIC','-shared','-fopenmp',
                        str(HERE/'strategies.cpp'),'-o',str(path)],check=True)
        lib = ct.CDLL(str(path))
    def ptr(dtype):
        return np.ctypeslib.ndpointer(dtype, flags='C_CONTIGUOUS')
    head = [ct.c_int,ptr(np.int64),ptr(np.int32),ct.c_uint64]
    tail = [ptr(np.uint8),ptr(np.int32)]
    lib.run.argtypes = head+tail
    lib.plan.argtypes = head+[ct.c_uint64]+tail
    lib.run.restype = lib.plan.restype = None
    deck = v1.cards()
    assert deck.shape==(56,14) and set(deck[:,0])=={0,1,2,3,4}
    flex = 1 << v1.IDS.index('flexible_battery_charging')
    fabric = sum(1<<v1.IDS.index(cid) for cid in INSULATION)

    def simulate(b, streams):
        n = len(streams)
        future = np.cumsum(b['grid_vp'][::-1], axis=0)[::-1]
        parts = [b['heating_vp'],b['hp_grid'],b['grid_vp'],future,
                 b['heating_budget'],b['grid_budget'],b['credit']]
        params = np.concatenate([np.ravel(x) for x in parts]).astype(np.int32)
        assert params.size==926 and streams.shape==(n,612)
        original = np.empty((6,n,9),dtype=np.int32)
        new = np.empty((4,n,13),dtype=np.int32)
        lib.run(n,deck,params,flex,streams,original)
        lib.plan(n,deck,params,flex,fabric,streams,new)
        return dict(zip(RULES,[*original,*new],strict=True))
    return simulate


def reference(seed,rule,trace=None):
    """Slow independent play through the original Python Game methods."""
    g = game.Game(seed=seed)
    passes, choices = Random(f'pass:{seed}'), Random(f'choice:{seed}')
    def score(s):
        return sum(sum(s.balance(i)[0].values()) for i in range(r,4)) - (3-r)*s.balance(r)[0]['instant']
    def safe(s):
        return all(s.budget+sum(sum(s.balance(j)[1].values()) for j in range(r,i+1))>=0
                   for i in range(r,4))
    for r in range(4):
        while (visible:=g.choices()) and passes.random()>=.05:
            ranks = {}
            base = score(g)
            for cid in visible:
                c = game.CARDS[cid]
                if rule=='fabric' and c['heat']=='WP' and not (INSULATION & g.active):
                    continue
                a = g.preview(cid)
                if not safe(a):
                    continue
                gain = base-score(a)
                rank = (gain,-c['cost'],gain)
                if rule=='value' and gain>0:
                    rank = (gain/c['cost'] if c['cost'] else float('inf'),gain,-c['cost'])
                if rule=='pair':
                    for other in g.access.visible:
                        z = game.CARDS[other]
                        if other==cid or not a.allowed(z):
                            continue
                        both = a.preview(other)
                        if safe(both):
                            rank = max(rank,(base-score(both),-c['cost']-z['cost'],gain))
                if rank[0]>0:
                    ranks[cid] = rank
            if not ranks:
                break
            best = max(ranks.values())
            g.play(choices.choice([i for i in ranks if ranks[i]==best]))
        row = g.end_round()
        if trace is not None:
            trace.append(dict(seed=seed,rule=rule,round=r+1,played=' '.join(row['played']),
                              protection=row['tracks']['ws'],budget=row['budget'],
                              **row['emissions'],points_to_date=row['vp']))
    grid = [row['grid_import'] for row in g.rounds]
    pump = next((t['round'] for t in g.rounds if t['heat']=='WP'),0)
    return [g.vp,int(g.completed),sum(len(t['played']) for t in g.rounds),g.budget,
            game.HEAT.index(g.heat),pump,len(grid),max(grid),sum(grid),
            *(sum(t['emissions'][k] for t in g.rounds) for k in COMPONENTS)]
