"""Reproduce the 246,000 starts. Output sorted by design and seed."""
import csv, gzip, hashlib, io, json, platform, random, sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = HERE.parent/'klimsta_v1_1_0'
sys.path.insert(0,str(MODEL))
from game import Game, CARDS, simulate, deal
from strategies import NAMES, Policy

policies = (*NAMES, 'budget_check')
design = [('cooperative',2100000,10000,p) for p in (.05,0.,.25)] + [
    ('cap',2100000,10000,.05),('creative',3100000,500,.05),('expert',4100000,500,.05)]

def capped(seed, name, p):
    game = Game(seed=seed)
    policy = Policy(name,CARDS,seed)
    passes = random.Random(f'pass:{seed}')
    while not game.finished:
        options = game.choices()
        if options and passes.random() >= p:
            card = policy.choose(options,game)
            if card:
                game.play(card)
        game.end_round()
    return game

def block(args):
    mode, start, p = args
    rows = []
    for seed in range(start,start+50):
        hands = deal(seed)
        for name in policies:
            g = capped(seed,name,p) if mode=='cap' else simulate(seed,name,p,mode)
            if mode in ('cap','cooperative'):
                assert hands == g.hands
            assert g.completed == (len(g.rounds)==4 and g.budget>=0)
            cards = [c for r in g.rounds for c in r['played']]
            assert len(cards)==len(set(cards))
            parts = [sum(r['emissions'][k] for r in g.rounds) for k in ('heating','grid','operating','instant')]
            assert sum(parts)==g.vp
            assert mode!='cap' or all(len(r['played'])<=1 for r in g.rounds)
            rows.append([mode,p,seed,name,int(g.completed),len(g.rounds),g.budget,g.heat,len(cards),g.vp,*parts])
    return rows

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if __name__=='__main__':
    assert platform.python_version()=='3.13.6'
    out = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'results'
    out.mkdir(exist_ok=False)
    path=out/'starts.csv.gz'
    tasks = [(mode,s,p) for mode,start,n,p in design for s in range(start,start+n,50)]
    count=0
    with Pool(7) as workers, path.open('wb') as raw, gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=6) as z, io.TextIOWrapper(z,encoding='utf8',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow('mode p seed policy complete rounds budget heat buys score_to_stop heating grid operating instant'.split())
        for batch in workers.imap(block,tasks):
            writer.writerows(batch)
            count+=len(batch)
            if count%12000==0: print(count,flush=True)
    assert count==246000
    inputs=[MODEL/f for f in ('board.json','cards.csv','game.py','modes.py','strategies.py','sources.json')]+[HERE/'protocol.md',HERE/'run.py']
    with gzip.open(path) as f:
        digest=hashlib.sha256(f.read()).hexdigest()
    meta=dict(python=platform.python_version(),model='1.1.0',design=design,policies=policies,
              starts=count,inputs={f.name:sha(f) for f in inputs},uncompressed_sha256=digest)
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
