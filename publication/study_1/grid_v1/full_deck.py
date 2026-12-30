"""Re-evaluate both carbon policies on all cards and the same 10,000 cooperative offers."""
import csv
import gzip
import json
import platform
import sys
from multiprocessing import Pool
from pathlib import Path
from statistics import mean, stdev
from math import sqrt
from run_grid import HERE, STUDY, BOARD, TABLES, game, write, sha

POLICIES = ('decarbonizer','budget_check')


def block(args):
    path, start = args
    table = TABLES[path]
    game.BOARD = dict(BOARD,grid_vp=table)
    out = []
    for seed in range(start,start+100):
        for policy in POLICIES:
            g = game.simulate(seed,policy,.05)
            assert g.hands == game.deal(seed)
            # Fixed decisions. Correct both electricity conventions together, preserving
            # the explicit flexible-management exception. Do not recalculate funds.
            corrected, bought, hp_round = 0, set(), 0
            for t in g.rounds:
                bought.update(t['played'])
                x = t['tracks']
                pv = x['pv']
                excess = 0
                if 'flexible_battery_charging' not in bought:
                    excess = max(0,pv//2+min(pv,x['storage'])-pv)
                hp = 0
                if t['heat']=='WP':
                    cop = [2,2.5,3.333,4.54545,6.66][x['efficiency']-1]
                    hp = round((200-20*x['ws'])/(5*cop))
                    hp_round = hp_round or t['round']
                grid = max(0,t['raw_grid']+excess+hp-t['wp'])
                corrected += t['round_vp']-t['emissions']['grid']+table[t['round']-1][grid]
            assert not g.completed or corrected >= g.vp
            out.append(dict(path=path,seed=seed,rule=policy,completed=int(g.completed),
                            points_to_stop=g.vp,budget=g.budget,heat=g.heat,pump_round=hp_round,
                            adjusted=corrected if g.completed else ''))
    return out


def run(dest):
    if platform.python_version()!='3.13.6' or not __debug__:
        raise SystemExit('Use CPython 3.13.6 without optimisation.')
    source = STUDY/'results'/'starts.csv.gz'
    assert sha(source)==json.loads((STUDY/'results'/'manifest.json').read_text())['uncompressed_sha256']
    with gzip.open(source,'rt') as stream:
        base = {(int(x['seed']),x['policy']):(int(x['complete']),int(x['score_to_stop']),int(x['budget']),x['heat'])
                for x in csv.DictReader(stream) if x['mode']=='cooperative' and float(x['p'])==.05
                and x['policy'] in POLICIES}
    jobs = [(k,s) for k in TABLES for s in range(2100000,2110000,100)]
    with Pool(6) as pool:
        rows = [r for batch in pool.imap(block,jobs) for r in batch]
    assert len(rows)==100000 and len(base)==20000
    out=[]
    for path in TABLES:
        hits = {}
        for rule in POLICIES:
            group = [r for r in rows if r['rule']==rule and r['path']==path]
            if path=='board':
                for r in group:
                    assert base[r['seed'],rule]==(r['completed'],r['points_to_stop'],r['budget'],r['heat'])
            assert [r['seed'] for r in group]==list(range(2100000,2110000))
            hits[rule]=[int(r['completed'] and r['points_to_stop']<300) for r in group]
            out.append(dict(path=path,rule=rule,n=len(group),finished=sum(r['completed'] for r in group),
                            target=sum(hits[rule]),adjusted_target=sum(r['completed'] and r['adjusted']<300 for r in group),
                            pump_r1=sum(r['pump_round']==1 for r in group),difference_pp='',lo='',hi=''))
        d = [(s-c)*100 for c,s in zip(hits[POLICIES[0]],hits[POLICIES[1]])]
        half = 1.96*stdev(d)/sqrt(len(d))
        out[-1].update(difference_pp=mean(d),lo=round(mean(d)-half,5),hi=round(mean(d)+half,5))
    write(dest/'full.csv.gz',rows)
    write(dest/'full_summary.csv',out)
    meta = json.loads((dest/'manifest.json').read_text())
    meta['inputs']['grid_v1/full_deck.py']=sha(HERE/'full_deck.py')
    for f in ('full.csv.gz','full_summary.csv'):
        meta['outputs'][f]=sha(dest/f)
    meta['full_deck']=dict(seed_range=[2100000,2109999],pass_probability=.05,rules=POLICIES,
                           reference_replays=20000,additional_policy_starts=80000)
    (dest/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results')
