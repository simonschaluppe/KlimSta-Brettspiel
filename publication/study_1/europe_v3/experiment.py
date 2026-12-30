"""Insulation timing with current-offer policies and matched future offers."""
from pathlib import Path
import ctypes as ct
import random
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'europe_v2'
sys.path.insert(0,str(OLD))
from engine import v1, climates, game, INSULATION, COMPONENTS, python_model

RULES = ('horizon','fabric','opening','protection','visible','running','pair','pair_gate')
FIELDS = (*v1.FIELDS,*COMPONENTS,'first_gate','reason','first_buy','first_ins','r1_points','r1_budget','r1_heat')
SAMPLES = {'original':2100000,'fresh':6100000}
CELLS = ('neither','insulation','pump','both')
N = 10000
PUMPS = {cid for cid,card in game.CARDS.items() if card['heat']=='WP'}


def compile_engine():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'decisions.so'
        subprocess.run(['g++','-std=c++17','-Wall','-O3','-fPIC','-shared','-fopenmp',
                        str(HERE/'decisions.cpp'),'-o',str(path)],check=True)
        run = ct.CDLL(str(path)).compare
    def ptr(dtype):
        return np.ctypeslib.ndpointer(dtype,flags='C_CONTIGUOUS')
    run.argtypes = [ct.c_int,ct.c_int,ptr(np.int64),ptr(np.int32),ct.c_uint64,ct.c_uint64,
                    ptr(np.uint8),ptr(np.int32)]
    run.restype = None
    deck = v1.cards()
    flex = 1 << v1.IDS.index('flexible_battery_charging')
    fabric = sum(1<<v1.IDS.index(cid) for cid in INSULATION)

    def simulate(b, streams, count=len(RULES)):
        n = len(streams)
        future = np.cumsum(b['grid_vp'][::-1],axis=0)[::-1]
        parts = [b['heating_vp'],b['hp_grid'],b['grid_vp'],future,
                 b['heating_budget'],b['grid_budget'],b['credit']]
        params = np.concatenate([np.ravel(x) for x in parts]).astype(np.int32)
        assert params.size==926 and streams.shape==(n,612) and deck.shape==(56,14)
        assert 1<=count<=8 and len(FIELDS)==20
        out = np.empty((count,n,20),dtype=np.int32)
        run(n,count,deck,params,flex,fabric,streams,out)
        assert (out[:,:,3]>=0).all() and (out[:,:,0]==out[:,:,9:13].sum(axis=2)).all()
        return dict(zip(RULES[:count],out,strict=True))
    return simulate


def schedules(start, original):
    """Keep R1 and R4 fixed across arms. Exchange one card per factor between R2 and R3."""
    is_i = np.array([cid in INSULATION for cid in v1.IDS])
    is_p = np.array([cid in PUMPS for cid in v1.IDS])
    valid = np.zeros(len(original),bool)
    arms = [original.copy() for _ in CELLS]
    for j,stream in enumerate(original):
        seen = set(stream[:12])
        rest = [i for i in range(len(v1.IDS)) if i not in seen]
        rng = random.Random(f'offer:{start+j}')
        rng.shuffle(rest)
        ins = next((i for i in rest if is_i[i]),None)
        pump = next((i for i in rest if is_p[i]),None)
        if ins is None or pump is None:
            continue
        valid[j] = True
        other = [i for i in rest if not is_i[i] and not is_p[i]][:12]
        tail = [i for i in rest if i not in [ins,pump,*other]]
        rng.shuffle(tail)
        slots = [rng.sample(range(12),12) for _ in range(2)]
        for k,arm in enumerate(arms):
            a,b = [*other],[ins,pump,*tail[:10]]
            for index in range(2):
                if k & (1<<index):
                    a[index],b[index] = b[index],a[index]
            arm[j,12:24] = np.array(a)[slots[0]]
            arm[j,24:36] = np.array(b)[slots[1]]
            arm[j,36:48] = tail[10:22]
    for k,arm in enumerate(arms):
        assert np.array_equal(arm[:,:12],original[:,:12])
        assert np.array_equal(arm[:,36:],arms[0][:,36:])
        assert np.array_equal(np.sort(arm[:,:48]),np.sort(arms[0][:,:48]))
        assert (np.diff(np.sort(arm[:,:48]))>0).all()
        r2 = arm[valid,12:24]
        assert (is_i[r2].sum(axis=1)==k%2).all() and (is_p[r2].sum(axis=1)==k//2).all()
    return valid,dict(zip(CELLS,arms,strict=True))
