"""Post hoc score diagnostics with fixed actions. No policy or budget re-optimisation."""
import csv, sys, gzip
from pathlib import Path
from multiprocessing import Pool
from run import HERE, simulate
from game import BOARD
d=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'

def diagnose(row):
    seed=int(row['seed'])
    game=simulate(seed,row['policy'],.05)
    assert game.completed and game.vp==int(row['score_to_stop'])
    active=set()
    excess=hp=flex=0
    for i,r in enumerate(game.rounds):
        active.update(r['played'])
        t=r['tracks']
        p,s=t['pv'],t['storage']
        g=r['grid_import']
        table=BOARD['grid_vp'][i]
        if 'flexible_battery_charging' not in active:
            shift=max(0,p//2+min(p,s)-p)
            excess+=table[max(0,r['raw_grid']+shift)]-table[g]
        else:
            flex+=1
        if r['heat']=='WP':
            cop=[2,2.5,3.333,4.54545,6.66][t['efficiency']-1]
            alt=round((200-20*t['ws'])/(5*cop))
            hp+=table[max(0,r['raw_grid']+alt-r['wp'])]-table[g]
    return seed,row['policy'],game.vp,flex,excess,hp

if __name__=='__main__':
    with gzip.open(d/'starts.csv.gz','rt') as f:
        rows=[r for r in csv.DictReader(f) if r['mode']=='cooperative' and float(r['p'])==.05 and
              r['policy'] in ['budget_check','decarbonizer'] and r['complete']=='1']
    with Pool(6) as pool, (d/'diagnostic.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['seed','policy','score','flex_rounds','pv_delta','hp_delta'])
        w.writerows(pool.imap(diagnose,rows,chunksize=50))
