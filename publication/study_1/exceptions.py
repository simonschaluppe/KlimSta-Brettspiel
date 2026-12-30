"""Post hoc traces for every main deal lost to the screening policy."""
from run import simulate, Game, HERE
from pathlib import Path
import gzip,csv,sys
d=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'
finished={'decarbonizer':set(),'budget_check':set()}
with gzip.open(d/'starts.csv.gz','rt') as f:
    for r in csv.DictReader(f):
        if r['mode']=='cooperative' and float(r['p'])==.05 and r['complete']=='1' and r['policy'] in finished:
            finished[r['policy']].add(int(r['seed']))
lost=sorted(finished['decarbonizer']-finished['budget_check'])
assert lost==[2104465,2105412]
with (d/'exceptions.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['seed','policy','round','card_or_stop','cash','heat_income','grid_income','satisfaction','if_settled_now','actual_end_budget'])
    for seed in lost:
        for name in finished:
            g=Game(seed=seed)
            for r in simulate(seed,name,.05).rounds:
                for card in r['played'] or ['stop']:
                    if card!='stop':g.play(card)
                    income=g.balance(r['round']-1)[1]
                    w.writerow([seed,name,r['round'],card,g.budget,*income.values(),g.budget+sum(income.values()),r['budget']])
                assert g.end_round()==r
