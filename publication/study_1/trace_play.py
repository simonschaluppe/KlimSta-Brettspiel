"""Reconstruct choices for the 60,000 original primary starts. No new deals."""
import csv, gzip, json, hashlib, io
from multiprocessing import Pool
from pathlib import Path
from run import HERE, MODEL, CARDS, Game, simulate, sha, platform
from collections import Counter

def replay(row):
    seed=int(row['seed'])
    game=simulate(seed,row['policy'],.05)
    assert (int(game.completed),game.budget,game.vp,game.heat,len(game.rounds))==(
        int(row['complete']),int(row['budget']),int(row['score_to_stop']),row['heat'],int(row['rounds']))
    shadow=Game(game.hands)
    plays=[]
    for r in game.rounds:
        for c in r['played']:
            legal=shadow.choices()
            assert c in legal
            plays.append((c,r['round'],legal))
            shadow.play(c)
        assert shadow.end_round()==r
    assert len(plays)==int(row['buys'])
    return (seed,row['policy'],int(game.completed),game.vp,game.rounds[-1]['grid_import'],
        [r['budget'] for r in game.rounds],plays)

if __name__=='__main__':
    assert platform.python_version()=='3.13.6'
    with (HERE/'Table_S1.csv').open(encoding='utf-8-sig') as f:
        assert list(CARDS)==[r['id'] for r in csv.DictReader(f)]
    dest=HERE/'visual_data'
    dest.mkdir(exist_ok=True)
    src=HERE/'results'/'starts.csv.gz'
    meta=json.loads((src.parent/'manifest.json').read_text())
    for name,val in meta['inputs'].items():
        assert sha((MODEL/name if (MODEL/name).exists() else HERE/name))==val
    with gzip.open(src) as f:
        assert hashlib.sha256(f.read()).hexdigest()==meta['uncompressed_sha256']
    with gzip.open(src,'rt') as f:
        rows=[r for r in csv.DictReader(f) if r['mode']=='cooperative' and float(r['p'])==.05]
    assert len(rows)==60000
    opp=Counter()
    with Pool(7) as workers, (dest/'paths.csv.gz').open('wb') as raw, gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='') as z, io.TextIOWrapper(z,encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['seed','policy','completed','score_to_stop','grid_to_stop','budget1','budget2','budget3','budget4','card_rounds'])
        for seed,pol,complete,score,grid,budgets,plays in workers.imap(replay,rows,chunksize=32):
            for c,i,legal in plays:
                opp.update((pol,card) for card in legal)
            timing={c:str(i) for c,i,legal in plays}
            w.writerow([seed,pol,complete,score,grid,*budgets,*['']*(4-len(budgets)),'x'+''.join(timing.get(c,'0') for c in CARDS)])
    with (dest/'opportunities.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['policy','id','legal_purchase_steps'])
        w.writerows([p,c,n] for (p,c),n in sorted(opp.items()))
